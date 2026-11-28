#!/usr/bin/env python3
"""Export T3 Code into an Obsidian vault as Markdown.

Sources, all read-only:
  ~/.t3/userdata/statev2.sqlite            projects, threads, runs, messages
  ~/.local/state/t3-workflow/tickets.sqlite tickets, approvals, proofs
  ~/.local/state/t3-workflow/reports/       the markdown reports already produced

Output: one note per thread, ticket and report, plus generated index notes. Every
generated file says `generated: true` in its frontmatter; a file without that marker
is never overwritten, so hand-written notes are safe.

    python3 tools/sync_t3.py --vault . --dry-run
    python3 tools/sync_t3.py --vault . --project t3-workflow --limit 50
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
from datetime import datetime, timezone
from urllib.parse import unquote
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from frontmatter import render_frontmatter as frontmatter  # noqa: E402
from locking import locked  # noqa: E402

HOME = Path.home()
T3_DB = Path(os.environ.get("T3_DB", HOME / ".t3/userdata/statev2.sqlite"))
TICKETS_DB = Path(os.environ.get("T3_TICKETS_DB", HOME / ".local/state/t3-workflow/tickets.sqlite"))
REPORTS_DIR = Path(os.environ.get("T3_REPORTS_DIR", HOME / ".local/state/t3-workflow/reports"))
MESSAGE_LIMIT = 4000
BAD_CHARS = re.compile(r'[<>:"/\\|?*\[\]#^\x00-\x1f]')


def log(message: str) -> None:
    print(message, flush=True)


def slug(text: str, limit: int = 60) -> str:
    text = BAD_CHARS.sub(" ", text or "").strip()
    text = re.sub(r"\s+", " ", text)
    return text[:limit].strip() or "untitled"


def short_id(thread_id: str) -> str:
    """Potongan id yang stabil dan mudah dibaca, untuk nama berkas dan wikilink."""
    decoded = unquote(thread_id)
    tail = decoded.split(":")[-1].split("/")[-1]
    clean = re.sub(r"[^0-9a-zA-Z-]", "", tail)
    return (clean or decoded[-8:])[:8]


def is_generated(path: Path) -> bool:
    if not path.exists():
        return True
    head = path.read_text(errors="replace")[:400]
    return "generated: true" in head


def write(path: Path, content: str, dry_run: bool, stats: dict) -> None:
    if path.is_symlink():
        stats.setdefault("skipped_symlink", []).append(str(path))
        return
    if path.exists() and not is_generated(path):
        stats["skipped_manual"].append(str(path))
        return
    # Catat semua path yang seharusnya ada, bukan hanya yang berubah: prune memakai ini.
    stats.setdefault("keep_paths", set()).add(str(path))
    if path.exists() and path.read_text(errors="replace") == content:
        stats["unchanged"] += 1
        return
    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    stats["written"] += 1


# ---------------------------------------------------------------- sources


def t3_connection() -> sqlite3.Connection | None:
    if not T3_DB.exists():
        return None
    con = sqlite3.connect(f"file:{T3_DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def t3_projects(con: sqlite3.Connection) -> list[dict]:
    rows = con.execute(
        "select project_id, title, workspace_root, updated_at from projection_projects "
        "where deleted_at is null order by lower(title)"
    ).fetchall()
    return [dict(r) for r in rows]


def t3_threads(con: sqlite3.Connection, limit: int, project: str | None = None) -> list[dict]:
    """Threads newest first. `project` filters by substring before LIMIT, so a
    filtered sync is not truncated by unrelated projects."""
    rows = con.execute(
        """
        select t.thread_id, t.title, t.project_id, t.created_at, t.updated_at,
               t.default_provider, t.archived_at, t.payload_json, p.title as project,
               (select r.status from orchestration_v2_projection_runs r
                 where r.thread_id = t.thread_id order by r.ordinal desc limit 1) as status,
               (select m.payload_json from orchestration_v2_projection_messages m
                 where m.thread_id = t.thread_id and m.role = 'assistant'
                 order by m.created_at desc limit 1) as last_payload
        from orchestration_v2_projection_threads t
        left join projection_projects p on p.project_id = t.project_id
        where t.deleted_at is null
          and (? is null or lower(coalesce(p.title, '')) like '%' || lower(?) || '%')
        order by t.updated_at desc
        limit ?
        """,
        (project, project, limit),
    ).fetchall()
    return [dict(r) for r in rows]


def t3_thread_refs(con: sqlite3.Connection) -> list[dict]:
    """Setiap thread aktif tanpa limit: prune tidak boleh menghapus yang di luar --limit."""
    rows = con.execute(
        """
        select t.thread_id, t.title, t.created_at, p.title as project
        from orchestration_v2_projection_threads t
        left join projection_projects p on p.project_id = t.project_id
        where t.deleted_at is null
        """
    ).fetchall()
    return [dict(r) for r in rows]


def t3_messages(con: sqlite3.Connection, thread_id: str, limit: int = 200) -> list[dict]:
    rows = con.execute(
        "select role, created_at, payload_json from orchestration_v2_projection_messages "
        "where thread_id = ? order by created_at limit ?",
        (thread_id, limit),
    ).fetchall()
    out = []
    for row in rows:
        try:
            payload = json.loads(row["payload_json"] or "{}")
        except json.JSONDecodeError:
            payload = {}
        text = str(payload.get("text") or payload.get("content") or "").strip()
        if not text:
            continue
        if len(text) > MESSAGE_LIMIT:
            text = text[:MESSAGE_LIMIT] + f"\n\n… (dipotong, {len(text)} karakter)"
        out.append({"role": row["role"], "at": row["created_at"], "text": text})
    return out


def ticket_rows() -> list[dict]:
    if not TICKETS_DB.exists():
        return []
    con = sqlite3.connect(f"file:{TICKETS_DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        rows = con.execute("select * from tickets order by created_at").fetchall()
    finally:
        con.close()
    return [dict(r) for r in rows]


def report_files() -> list[Path]:
    if not REPORTS_DIR.exists():
        return []
    return sorted(REPORTS_DIR.glob("*.md"))


# ---------------------------------------------------------------- render


def settled_state(thread: dict) -> tuple[bool, str]:
    """T3 stores settledAt in the thread payload; the projection can lag, so derive it
    from the latest run status as a fallback."""
    settled_at = ""
    try:
        payload = json.loads(thread.get("payload_json") or "{}")
        settled_at = str(payload.get("settledAt") or "")
    except (json.JSONDecodeError, TypeError):
        settled_at = ""
    settled = bool(settled_at) or (thread.get("status") in ("completed", "idle"))
    return settled, settled_at


def thread_note_name(thread: dict) -> str:
    day = (thread.get("created_at") or "")[:10]
    title = slug(thread.get("title") or "untitled", 70)
    return f"{day} {title} ({short_id(thread['thread_id'])}).md"


def thread_note(thread: dict, messages: list[dict], project_index: str,
                linked_tickets: list[dict] | None = None) -> tuple[str, str]:
    name = thread_note_name(thread)
    settled, settled_at = settled_state(thread)
    fm = frontmatter(
        {
            "type": "thread",
            "thread_id": thread["thread_id"],
            "project": thread.get("project") or "",
            "status": thread.get("status") or "",
            "settled": settled,
            "settled_at": settled_at,
            "provider": thread.get("default_provider") or "",
            "created": thread.get("created_at") or "",
            "updated": thread.get("updated_at") or "",
            "source": "t3",
            "generated": True,
        }
    )
    body = [
        fm,
        "",
        f"# {thread.get('title') or 'Untitled thread'}",
        "",
        f"- Project: [[{project_index}]]",
        f"- Status: `{thread.get('status') or 'unknown'}`",
    ]
    if thread.get("default_provider"):
        body.append(f"- Harness: `{thread['default_provider']}`")
    body += ["", "## Transcript", ""]
    if not messages:
        body.append("_No message text stored for this thread._")
    for message in messages:
        stamp = (message["at"] or "")[:16].replace("T", " ")
        body += [f"### {stamp} · {message['role']}", "", message["text"], ""]
    body += ["", "## Links", "", f"- Back to [[{project_index}]]"]
    for ticket in linked_tickets or []:
        project_title = ticket.get("project") or thread.get("project") or ""
        qualified = ticket_note_name(project_title, ticket["id"])[:-3]
        body.append(f"- Ticket: [[{qualified}]] — `{ticket.get('status')}` · {ticket.get('title')}")
    body.append("")
    return name, "\n".join(body)


def project_index_note(project: dict, threads: list[tuple[str, dict]], tickets: list[tuple[str, dict]]) -> str:
    fm = frontmatter(
        {
            "type": "project",
            "project_id": project["project_id"],
            "workspace": project.get("workspace_root") or "",
            "source": "t3",
            "generated": True,
        }
    )
    lines = [fm, "", f"# {project['title']}", "", f"Workspace: `{project.get('workspace_root') or '-'}`", ""]
    lines += ["## Threads", ""]
    if threads:
        for name, thread in threads:
            lines.append(f"- [[{name[:-3]}]] — `{thread.get('status') or 'unknown'}`")
    else:
        lines.append("_None exported yet._")
    lines += ["", "## Tickets", ""]
    if tickets:
        for name, ticket in tickets:
            lines.append(f"- [[{name[:-3]}]] — `{ticket.get('status')}` · {ticket.get('title')}")
    else:
        lines.append("_None exported yet._")
    lines.append("")
    return "\n".join(lines)


def ticket_note_name(project: str, ticket_id: str) -> str:
    """Qualified basename: ticket ids repeat across projects, so the bare id is ambiguous."""
    return f"{slug(project or 'Unsorted', 40)} {ticket_id}.md"


def report_note_name(project: str, ticket_id: str) -> str:
    return f"Report {slug(project or 'Unsorted', 40)} {ticket_id}.md"


def note_ticket_id(text: str) -> str | None:
    match = re.search(r'^ticket:\s*"?([^"\n]+)"?', text, re.MULTILINE)
    return match.group(1).strip() if match else None


def ticket_note(ticket: dict, thread_name: str | None, project_index: str) -> tuple[str, str]:
    fm = frontmatter(
        {
            "type": "ticket",
            "ticket": ticket["id"],
            "status": ticket.get("status"),
            "priority": ticket.get("priority"),
            "project": ticket.get("project") or "",
            "provider": ticket.get("provider") or "",
            "model": ticket.get("model") or "",
            "profile": ticket.get("model_profile") or "",
            "thread_id": ticket.get("thread_id") or "",
            "branch": ticket.get("branch") or "",
            "pr_url": ticket.get("pr_url") or "",
            "updated": ticket.get("updated_at") or "",
            "source": "t3-workflow",
            "generated": True,
        }
    )
    lines = [fm, "", f"# {ticket['id']} · {ticket.get('title')}", ""]
    lines.append(f"- Project: [[{project_index}]]")
    if thread_name:
        lines.append(f"- Thread: [[{thread_name[:-3]}]]")
    lines.append(f"- Status: `{ticket.get('status')}` · priority `{ticket.get('priority')}`")
    if ticket.get("report_path"):
        lines.append(f"- Report: [[{report_note_name(ticket.get('project') or '', ticket['id'])[:-3]}]]")
    if ticket.get("test_cmd"):
        lines += ["", "## Test command", "", "```bash", ticket["test_cmd"], "```"]
    if ticket.get("body"):
        lines += ["", "## Context", "", ticket["body"]]
    if ticket.get("proof"):
        proof = ticket["proof"]
        if len(proof) > MESSAGE_LIMIT:
            proof = proof[:MESSAGE_LIMIT] + "\n… (dipotong)"
        lines += ["", "## Proof", "", "```", proof, "```"]
    if ticket.get("note"):
        lines += ["", "## Note", "", ticket["note"]]
    lines.append("")
    return ticket_note_name(ticket.get("project") or "", ticket["id"]), "\n".join(lines)


def report_note(path: Path, ticket: dict | None = None, project_index: str = "") -> str:
    text = path.read_text(errors="replace")
    # Report already starts with "# T-xxxx · …"; add frontmatter so the vault can index it.
    fm = frontmatter(
        {
            "type": "report",
            "ticket": path.stem,
            "project": (ticket or {}).get("project") or "",
            "source": "t3-workflow",
            "generated": True,
        }
    )
    links = ["", "## Links", ""]
    if ticket:
        links.append(f"- Ticket: [[{ticket_note_name(ticket.get('project') or '', ticket['id'])[:-3]}]]")
    if project_index:
        links.append(f"- Project: [[{project_index}]]")
    return fm + "\n\n" + text.rstrip() + "\n" + "\n".join(links) + "\n"


# ---------------------------------------------------------------- main


def sync(vault: Path, project_filter: str | None, limit: int, dry_run: bool,
         purge: bool = False, lock: bool = True) -> dict:
    """Full export. Holds the writer lock so an ingest cannot interleave a render+commit."""
    if not lock:
        return _sync(vault, project_filter, limit, dry_run, purge)
    with locked(vault):
        return _sync(vault, project_filter, limit, dry_run, purge)


def _sync(vault: Path, project_filter: str | None, limit: int, dry_run: bool,
          purge: bool = False) -> dict:
    stats = {"written": 0, "unchanged": 0, "skipped_manual": [], "projects": 0, "threads": 0, "tickets": 0, "reports": 0}
    con = t3_connection()
    projects = t3_projects(con) if con else []
    threads = t3_threads(con, limit, project_filter) if con else []
    if project_filter:
        projects = [p for p in projects if project_filter.lower() in p["title"].lower()]
    stats["projects"] = len(projects)

    # Sumber yang gagal dibaca tidak boleh dianggap "semua tiket dihapus": itu akan
    # mengarsipkan catatan yang masih hidup. Prune dimatikan untuk run ini.
    tickets_ok = TICKETS_DB.exists()
    try:
        tickets = ticket_rows()
    except sqlite3.Error:
        tickets, tickets_ok = [], False
    reports_ok = REPORTS_DIR.exists()
    try:
        reports = report_files()
    except OSError:
        reports, reports_ok = [], False

    projects_dir = vault / "10 Projects"
    ticket_project = {t["id"]: (t.get("project") or "t3-workflow") for t in tickets}
    tickets_by_thread: dict[str, list[dict]] = {}
    for ticket in tickets:
        if ticket.get("thread_id"):
            tickets_by_thread.setdefault(ticket["thread_id"], []).append(ticket)

    thread_names: dict[str, str] = {}
    threads_by_project: dict[str, list[tuple[str, dict]]] = {}
    for thread in threads:
        messages = t3_messages(con, thread["thread_id"]) if con else []
        project_title = thread.get("project") or "Unsorted"
        project_slug = slug(project_title, 50)
        index_name = f"{project_slug} Index"
        name, content = thread_note(
            thread, messages, index_name, tickets_by_thread.get(thread["thread_id"])
        )
        write(projects_dir / project_slug / name, content, dry_run, stats)
        thread_names[thread["thread_id"]] = name  # basename: unik karena memuat id thread
        threads_by_project.setdefault(project_title, []).append((name, thread))
        stats["threads"] += 1

    tickets_by_project: dict[str, list[tuple[str, dict]]] = {}
    for ticket in tickets:
        project_title = ticket.get("project") or "Unsorted"
        project_slug = slug(project_title, 50)
        index_name = f"{project_slug} Index"
        thread_name = thread_names.get(ticket.get("thread_id") or "")
        name, content = ticket_note(ticket, thread_name, index_name)
        write(projects_dir / project_slug / "Tickets" / name, content, dry_run, stats)
        tickets_by_project.setdefault(project_title, []).append((name, ticket))
        stats["tickets"] += 1

    if not project_filter:
        for project in projects:
            name = f"{slug(project['title'], 50)}/{slug(project['title'], 50)} Index.md"
            content = project_index_note(
                project,
                threads_by_project.get(project["title"], []),
                tickets_by_project.get(project["title"], []),
            )
            write(projects_dir / name, content, dry_run, stats)

    if not project_filter:
        home = [
            frontmatter({"type": "index", "source": "t3", "generated": True}),
            "",
            "# Home",
            "",
            "Start here. Generated indexes point at the T3 projects; manual zones are below.",
            "",
            "## Projects",
            "",
        ]
        for project in projects:
            home.append(f"- [[{slug(project['title'], 50)} Index]] — {project['title']}")
        home += ["", "## Manual zones", ""]
        if (vault / "90 Meta/Conventions.md").exists():
            home.append("- [[Conventions]] — how this vault is organised")
        home += [
            "- `00 Inbox/` — quick capture",
            "- `20 Areas/`, `30 Resources/`, `40 Archive/`",
            "",
        ]
        write(vault / "Home.md", "\n".join(home), dry_run, stats)

    tickets_by_id = {t["id"]: t for t in tickets}
    for report in reports:
        # Basename memuat proyek: id tiket berulang antar-proyek, [[T-0001]] akan ambigu.
        ticket = tickets_by_id.get(report.stem)
        project_title = ticket_project.get(report.stem, "t3-workflow")
        write(
            projects_dir / slug(project_title, 50) / "Reports" / report_note_name(project_title, report.stem),
            report_note(report, ticket, f"{slug(project_title, 50)} Index"), dry_run, stats,
        )
        stats["reports"] += 1

    keep_paths = {str(p) for p in stats.get("keep_paths", set())}
    # Prune hanya untuk sync penuh dan hanya jika sumber benar-benar terbaca. DB yang hilang
    # atau terkunci tidak boleh dianggap "semua thread dihapus".
    # Default: arsipkan ke 40 Archive/, jangan hapus — vault ini dimaksudkan sebagai riwayat.
    if not dry_run and not project_filter and con is not None and tickets_ok and reports_ok:
        for project in projects:
            keep_paths.add(str(projects_dir / slug(project["title"], 50) / f"{slug(project['title'], 50)} Index.md"))
        for thread in t3_thread_refs(con):
            keep_paths.add(str(projects_dir / slug(thread.get("project") or "Unsorted", 50) / thread_note_name(thread)))
        for ticket in tickets:
            project_title = ticket.get("project") or "Unsorted"
            keep_paths.add(str(projects_dir / slug(project_title, 50) / "Tickets" / ticket_note_name(project_title, ticket["id"])))
        for report in reports:
            project_title = ticket_project.get(report.stem, "t3-workflow")
            keep_paths.add(str(projects_dir / slug(project_title, 50) / "Reports" / report_note_name(project_title, report.stem)))
        active_tickets: dict[str, set[str]] = {}
        active_reports: dict[str, set[str]] = {}
        for ticket in tickets:
            project_title = ticket.get("project") or "Unsorted"
            active_tickets.setdefault(slug(project_title, 50), set()).add(ticket["id"])
        for report in reports:
            project_title = ticket_project.get(report.stem, "t3-workflow")
            active_reports.setdefault(slug(project_title, 50), set()).add(report.stem)

        # Catatan yang aktif kembali tidak boleh punya kembaran di arsip.
        archive_root = vault / "40 Archive"
        for active in list(keep_paths):
            archived = archive_root / Path(active).relative_to(vault)
            if archived.is_file():
                archived.unlink()
                stats["restored"] = stats.get("restored", 0) + 1
        archive_projects = archive_root / "10 Projects"
        if archive_projects.is_dir():
            for archived in list(archive_projects.rglob("*.md")):
                head = archived.read_text(errors="replace")[:400]
                if "generated: true" not in head:
                    continue
                ticket_id = note_ticket_id(head)
                if not ticket_id:
                    continue
                parts = archived.relative_to(archive_projects).parts
                project_dir = parts[0] if parts else ""
                if 'type: "ticket"' in head:
                    active = ticket_id in active_tickets.get(project_dir, set())
                elif 'type: "report"' in head:
                    active = ticket_id in active_reports.get(project_dir, set())
                else:
                    active = False
                if active:
                    archived.unlink()
                    stats["restored"] = stats.get("restored", 0) + 1

        for stale in list((vault / "10 Projects").rglob("*.md")):
            head = stale.read_text(errors="replace")[:400]
            if "generated: true" not in head:
                continue
            if str(stale) in keep_paths:
                continue
            if 'source: "t3' not in head and 'source: "t3-workflow' not in head:
                continue
            if stale.is_symlink():
                stats.setdefault("skipped_symlink", []).append(str(stale))
                continue
            ticket_id = note_ticket_id(head)
            project_dir = stale.relative_to(projects_dir).parts[0]
            if ticket_id:
                if 'type: "ticket"' in head:
                    renamed = ticket_id in active_tickets.get(project_dir, set())
                elif 'type: "report"' in head:
                    renamed = ticket_id in active_reports.get(project_dir, set())
                else:
                    renamed = False
                if renamed:
                    stale.unlink()  # nama lama; catatan aktif sudah ditulis dengan nama baru
                    stats["renamed"] = stats.get("renamed", 0) + 1
                    continue
            relative = stale.relative_to(vault)
            target = vault / "40 Archive" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            text = stale.read_text(errors="replace")
            stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            if text.startswith("---\n"):
                end = text.find("\n---", 4)
                text = (text[:end] + f'\ndeleted_in_source: true\narchived_at: "{stamp}"' + text[end:])
            if purge:
                stale.unlink()
            else:
                target.write_text(text, encoding="utf-8")
                stale.unlink()
            stats["pruned"] = stats.get("pruned", 0) + 1
            stats.setdefault("archived", 0)
            stats["archived"] += 0 if purge else 1

    manifest = {
        "source": str(T3_DB),
        "ticketsSource": str(TICKETS_DB),
        "reportsSource": str(REPORTS_DIR),
        "counts": {k: stats[k] for k in ("projects", "threads", "tickets", "reports")},
        "skippedManual": stats["skipped_manual"],
        "pruned": stats.get("pruned", 0),
        "archived": stats.get("archived", 0),
    }
    if not dry_run:
        target = vault / "90 Meta/_sync.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        # Tanpa field yang berubah tiap run: manifest tidak memicu commit kosong.
        payload = {**manifest, "syncedAt": datetime.now(timezone.utc).isoformat()}
        unchanged_manifest = False
        if target.exists():
            try:
                old = json.loads(target.read_text())
            except json.JSONDecodeError:
                old = {}
            old.pop("syncedAt", None)
            unchanged_manifest = old == manifest
        if not unchanged_manifest:
            target.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    if con:
        con.close()
    return stats


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--vault", default=str(Path.home() / "brain"))
    parser.add_argument("--project", default=None)
    parser.add_argument("--limit", type=int, default=300)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--purge", action="store_true", help="hapus permanen, jangan arsipkan")
    args = parser.parse_args()
    vault = Path(args.vault).expanduser()
    if not vault.is_dir():
        log(f"vault tidak ada: {vault}")
        return 2
    stats = sync(vault, args.project, args.limit, args.dry_run, purge=args.purge)
    log(
        f"{'DRYRUN ' if args.dry_run else ''}projects={stats['projects']} threads={stats['threads']} "
        f"tickets={stats['tickets']} reports={stats['reports']} written={stats['written']} "
        f"unchanged={stats['unchanged']} pruned={stats.get('pruned', 0)} "
        f"skipped_manual={len(stats['skipped_manual'])} "
        f"skipped_symlink={len(stats.get('skipped_symlink', []))}"
    )
    for path in stats["skipped_manual"][:5]:
        log(f"  dilewati (bukan generated): {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
