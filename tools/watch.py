#!/usr/bin/env python3
"""Watch the harnesses and keep the vault current.

One run does three things:

1. exports T3 + t3-workflow into the vault (`sync_t3.sync`),
2. writes `90 Meta/Status.md`: service state, T3 activity, tickets, approvals, harness sessions,
3. optionally commits the result (and pushes when a remote exists).

Designed to be run by a systemd user timer. It reads everything read-only and never
touches files outside the vault except `git` in the vault itself.

    python3 tools/watch.py --vault ~/brain --commit
    python3 tools/watch.py --vault ~/brain --no-sync --commit
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import check_vault  # noqa: E402
import sync_t3  # noqa: E402
from locking import locked  # noqa: E402

HOME = Path.home()
SERVICES = ("t3-bridge", "t3-watcher", "t3-board", "t3-wa-notify", "t3-backup.timer")
PI_SESSIONS = HOME / ".pi/agent/sessions"
OPENCODE_DB = HOME / ".local/share/opencode/opencode.db"
WORKFLOW_CONFIG = HOME / ".config/t3-workflow/config.json"
# Jeda antar percobaan push. Totalnya harus jauh di bawah TimeoutStartSec unit systemd.
PUSH_RETRY_DELAYS = (0, 5, 15)


def service_state(unit: str) -> str:
    try:
        proc = subprocess.run(
            ["systemctl", "--user", "is-active", unit],
            capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
    return (proc.stdout or "").strip() or "unknown"


def t3_activity() -> dict:
    """Thread counts by latest run status, and the threads currently running."""
    con = sync_t3.t3_connection()
    if con is None:
        return {"counts": {}, "running": [], "available": False}
    try:
        rows = con.execute(
            """
            select t.thread_id, t.title, p.title as project,
                   (select r.status from orchestration_v2_projection_runs r
                     where r.thread_id = t.thread_id order by r.ordinal desc limit 1) as status
            from orchestration_v2_projection_threads t
            left join projection_projects p on p.project_id = t.project_id
            where t.deleted_at is null
            """
        ).fetchall()
    except sqlite3.Error:
        # A locked database is not a reason to fail the whole run: the status feed
        # says it is unavailable and the sync keeps whatever it already has.
        return {"counts": {}, "running": [], "available": False}
    finally:
        con.close()
    counts: dict[str, int] = {}
    running = []
    for row in rows:
        status = row["status"] or "unknown"
        counts[status] = counts.get(status, 0) + 1
        if status in ("running", "waiting"):
            running.append(dict(row))
    return {"counts": counts, "running": running, "available": True}


def ticket_activity() -> dict:
    if not sync_t3.TICKETS_DB.exists():
        return {"counts": {}, "pending": 0, "stale": [], "available": False}
    con = sqlite3.connect(f"file:{sync_t3.TICKETS_DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        counts = {r["status"]: r["n"] for r in con.execute(
            "select status, count(*) as n from tickets group by status")}
        pending = con.execute("select count(*) from approvals where status='pending'").fetchone()[0]
        limit = 180
        if WORKFLOW_CONFIG.exists():
            try:
                limit = int((json.loads(WORKFLOW_CONFIG.read_text()).get("limits") or {})
                            .get("maxInProgressMinutes", 180) or 180)
            except (json.JSONDecodeError, OSError, ValueError):
                pass
        cutoff = datetime.now(timezone.utc) - timedelta(minutes=limit)
        stale = []
        for row in con.execute(
                "select id, title, project, claimed_at from tickets where status='in-progress'"):
            stamp = row["claimed_at"]
            if not stamp:
                continue
            try:
                started = datetime.fromisoformat(stamp)
            except ValueError:
                continue
            if started < cutoff:
                stale.append({"id": row["id"], "title": row["title"],
                              "project": row["project"], "since": stamp})
    except sqlite3.Error:
        return {"counts": {}, "pending": 0, "stale": [], "available": False}
    finally:
        con.close()
    return {"counts": counts, "pending": pending, "stale": stale, "available": True, "limit": limit}


def harness_activity() -> dict:
    since = datetime.now(timezone.utc) - timedelta(hours=24)
    pi = 0
    if PI_SESSIONS.exists():
        for path in PI_SESSIONS.rglob("*.jsonl"):
            try:
                if datetime.fromtimestamp(path.stat().st_mtime, timezone.utc) >= since:
                    pi += 1
            except OSError:
                continue
    opencode = 0
    if OPENCODE_DB.exists():
        try:
            con = sqlite3.connect(f"file:{OPENCODE_DB}?mode=ro", uri=True, timeout=5)
            cutoff_ms = int(since.timestamp() * 1000)
            opencode = con.execute(
                "select count(distinct session_id) from message where time_created >= ?", (cutoff_ms,)
            ).fetchone()[0]
            con.close()
        except sqlite3.Error:
            opencode = -1
    return {"pi": pi, "opencode": opencode}


def thread_links(vault: Path) -> dict[str, str]:
    """thread_id -> note basename, read from the notes already written."""
    links = {}
    for path in (vault / "10 Projects").rglob("*.md"):
        head = path.read_text(errors="replace")[:600]
        # frontmatter menulis string dengan tanda kutip: type: "thread"
        if not re.search(r'^type:\s*"?thread"?\s*$', head, re.M):
            continue
        match = re.search(r'^thread_id:\s*(.+)$', head, re.M)
        if match:
            links[match.group(1).strip().strip('"')] = f"[[{path.stem}]]"
    return links


def write_status(vault: Path, t3: dict, tickets: dict, harness: dict, sync_stats: dict | None) -> Path:
    stamp = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z")
    links = thread_links(vault)
    lines = [
        sync_t3.frontmatter({"type": "status", "source": "brain-watch", "generated": True}),
        "",
        "# Status",
        "",
        "## Services",
        "",
        "| Unit | State |",
        "|---|---|",
    ]
    for unit in SERVICES:
        lines.append(f"| `{unit}` | {service_state(unit)} |")

    lines += ["", "## T3 activity", ""]
    if t3["available"]:
        lines.append("| Latest run status | Threads |")
        lines.append("|---|---|")
        for status, count in sorted(t3["counts"].items()):
            lines.append(f"| `{status}` | {count} |")
        if t3["running"]:
            lines += ["", "Running now:", ""]
            for thread in t3["running"][:10]:
                link = links.get(thread["thread_id"])
                name = link or f"`{thread['thread_id'][:16]}…`"
                lines.append(f"- {name} — {thread['title'][:60]} ({thread['project'] or '-'})")
        else:
            lines += ["", "_No thread is running._"]
    else:
        lines.append("_T3 database not available on this machine._")

    lines += ["", "## Tickets", ""]
    if tickets["available"]:
        lines.append("| Status | Tickets |")
        lines.append("|---|---|")
        for status, count in sorted(tickets["counts"].items()):
            lines.append(f"| `{status}` | {count} |")
        lines += ["", f"Pending approvals: **{tickets['pending']}**"]
        if tickets["stale"]:
            lines += ["", f"In progress longer than {tickets['limit']} minutes:", ""]
            for item in tickets["stale"]:
                # Nama catatan tiket memuat proyek, jadi tautan harus memakai nama itu;
                # [[T-0001]] tidak menunjuk ke mana pun.
                note = sync_t3.ticket_note_name(item.get("project") or "", item["id"])[:-3]
                lines.append(f"- [[{note}]] — {item['title'][:50]} (since {item['since'][:16]})")
    else:
        lines.append("_Ticket database not available on this machine._")

    lines += ["", "## Harnesses (last 24h)", "", "| Harness | Sessions |", "|---|---|"]
    lines.append(f"| Pi | {harness['pi']} |")
    lines.append(f"| OpenCode | {'n/a' if harness['opencode'] < 0 else harness['opencode']} |")

    if sync_stats:
        counts = sync_stats.get("counts", {})
        lines += [
            "", "## Last sync", "",
            f"- projects {counts.get('projects', 0)} · threads {counts.get('threads', 0)} · "
            f"tickets {counts.get('tickets', 0)} · reports {counts.get('reports', 0)}",
            f"- written {sync_stats.get('written', 0)} · unchanged {sync_stats.get('unchanged', 0)} · "
            f"pruned {sync_stats.get('pruned', 0)}",
            "",
            "Back to [[Home]] · conventions: [[Conventions]]",
            "",
        ]
    target = vault / "90 Meta/Status.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(lines)
    # Stempel waktu hanya berubah bila isinya berubah; kalau tidak, timer akan
    # meng-commit setiap 15 menit tanpa ada perubahan nyata.
    if target.exists():
        old = target.read_text(errors="replace")
        old_body = re.sub(r"^Updated .*$", "", old, count=1, flags=re.M)
        if old_body == body:
            return target
    text = body.replace("# Status\n", f"# Status\n\nUpdated {stamp} by `tools/watch.py`.\n", 1)
    target.write_text(text, encoding="utf-8")
    return target


def commit(vault: Path, push: bool) -> tuple[bool, str]:
    def git(*args: str) -> tuple[int, str]:
        try:
            proc = subprocess.run(["git", "-C", str(vault), *args],
                                  capture_output=True, text=True, timeout=120)
        except subprocess.TimeoutExpired:
            # A hung fetch or push must become a retryable result, not a traceback:
            # the caller turns a failed push into a non-zero exit and an alert.
            return 124, f"git {' '.join(args)} melebihi 120 detik"
        except OSError as error:
            return 127, f"git tidak bisa dijalankan: {error}"
        return proc.returncode, (proc.stdout or proc.stderr or "").strip()

    # Hanya jalur generated. Perubahan kode/manual tidak boleh tersapu commit sync —
    # termasuk yang sudah di-`git add` orang lain: pathspec pada `git commit`
    # membuat index mereka tetap utuh. `40 Archive` dan `Home.md` ikut: keduanya
    # dihasilkan exporter, dan arsip yang tidak ter-commit bukan arsip.
    candidates = ["10 Projects", "40 Archive", "Home.md",
                  "90 Meta/Status.md", "90 Meta/_sync.json"]
    paths = [path for path in candidates if (vault / path).exists()]
    if not paths:
        return True, "tidak ada jalur generated"
    git("add", "-A", "--", *paths)
    code, staged = git("diff", "--cached", "--name-only", "--", *paths)
    if code != 0:
        return False, f"git diff gagal: {staged[:120]}"
    if not staged.strip():
        return True, "tidak ada perubahan generated untuk di-commit"
    stamp = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M")
    code, out = git("commit", "-m", f"chore(sync): {stamp}", "--", *paths)
    if code != 0:
        return False, f"commit gagal: {out[:160]}"
    if not push:
        return True, "commit dibuat (push tidak diminta)"
    code, remotes = git("remote")
    if code != 0 or not remotes.strip():
        return True, "commit dibuat; tidak ada remote untuk push"
    last = ""
    for attempt, delay in enumerate(PUSH_RETRY_DELAYS, start=1):
        if delay:
            time.sleep(delay)
        code, out = git("push")
        if code == 0:
            return True, f"commit + push (percobaan {attempt})"
        last = out
    return False, f"commit dibuat, push gagal setelah 3 percobaan: {last[:160]}"


def verify_vault(vault: Path) -> list[str]:
    """Vault tidak boleh di-commit saat ada tautan rusak, nama ganda, atau rahasia."""
    errors, _ = check_vault.check(vault)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--vault", default=str(HOME / "brain"))
    parser.add_argument("--no-sync", action="store_true")
    parser.add_argument("--commit", action="store_true")
    parser.add_argument("--push", action="store_true")
    parser.add_argument("--limit", type=int, default=300)
    args = parser.parse_args()
    vault = Path(args.vault).expanduser()
    if not vault.is_dir():
        print(f"vault tidak ada: {vault}")
        return 2

    with locked(vault):
        stats = None
        if not args.no_sync:
            stats = sync_t3.sync(vault, None, args.limit, dry_run=False, lock=False)
        status_path = write_status(vault, t3_activity(), ticket_activity(), harness_activity(), stats)
        print(f"status: {status_path}")
        problems = verify_vault(vault)
        if problems:
            for problem in problems[:20]:
                print(f"ERROR {problem}")
            print(f"{len(problems)} masalah; commit dilewati")
            return 1
        if args.commit:
            ok, message = commit(vault, args.push)
            print(f"git: {message}")
            if not ok:
                return 1
        return 0


if __name__ == "__main__":
    sys.exit(main())
