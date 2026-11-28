#!/usr/bin/env python3
"""The exporter is idempotent and the checker catches broken navigation."""

from __future__ import annotations

import importlib.util
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / file)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class Fixture:
    def __init__(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="brain-"))
        self.vault = self.tmp / "vault"
        for part in ("10 Projects", "90 Meta"):
            (self.vault / part).mkdir(parents=True)
        self.t3 = self.tmp / "statev2.sqlite"
        con = sqlite3.connect(self.t3)
        con.executescript(
            """
            create table projection_projects (project_id text, title text, workspace_root text, updated_at text, deleted_at text);
            create table orchestration_v2_projection_threads
              (thread_id text, project_id text, title text, created_at text, updated_at text,
               default_provider text, archived_at text, deleted_at text, payload_json text);
            create table orchestration_v2_projection_runs
              (run_id text, thread_id text, ordinal integer, status text);
            create table orchestration_v2_projection_messages
              (message_id text, thread_id text, role text, created_at text, payload_json text);
            """
        )
        con.execute("insert into projection_projects values ('p1','t3-workflow','/work/t3','2026-11-27T09:00:00Z',null)")
        con.execute("insert into projection_projects values ('p2','other-project','/work/other','2026-11-27T09:00:00Z',null)")
        con.execute("insert into orchestration_v2_projection_threads values "
                    "('thread-1','p1','Fix the board','2026-11-27T10:00:00Z','2026-11-27T11:00:00Z','pi',null,null,?)",
                    (json.dumps({"settledAt": "2026-11-27T12:00:00Z"}),))
        con.execute("insert into orchestration_v2_projection_runs values ('r1','thread-1',1,'completed')")
        con.execute("insert into orchestration_v2_projection_threads values "
                    "('thread-2','p2','Other work','2026-11-26T10:00:00Z','2026-11-26T11:00:00Z','pi',null,null,?)",
                    (json.dumps({"settledAt": None}),))
        con.execute("insert into orchestration_v2_projection_runs values ('r2','thread-2',1,'completed')")
        con.execute("insert into orchestration_v2_projection_messages values "
                    "('m1','thread-1','user','2026-11-27T10:00:01Z',?)",
                    (json.dumps({"text": "please fix it"}),))
        con.execute("insert into orchestration_v2_projection_messages values "
                    "('m2','thread-1','assistant','2026-11-27T10:05:00Z',?)",
                    (json.dumps({"text": "fixed, tests pass"}),))
        con.commit()
        con.close()

        self.tickets = self.tmp / "tickets.sqlite"
        con = sqlite3.connect(self.tickets)
        con.executescript(
            """
            create table tickets (id text, title text, body text, status text, priority integer,
              project text, model_profile text, test_cmd text, thread_id text, branch text, pr_url text,
              claimed_at text, claimed_by text, created_at text, updated_at text, note text,
              proof text, report_path text, pr_body_path text, requires_approval integer,
              attachment_path text, provider text, model text);
            """
        )
        con.execute("insert into tickets values "
                    "('T-0001','Fix the board','context','done',2,'t3-workflow','fast','make check',"
                    "'thread-1','ticket/t-0001','',null,null,'2026-11-27T09:00:00Z','2026-11-27T12:00:00Z',"
                    "'done','[LULUS] ok','','',0,'','pi','opencode-go/qwen3.8-max')")
        con.commit()
        con.close()

        self.reports = self.tmp / "reports"
        self.reports.mkdir()
        (self.reports / "T-0001.md").write_text("# T-0001 · Fix the board\n\n- **Status**: `done`\n")
        con = sqlite3.connect(self.tickets)
        con.execute("insert into tickets values "
                    "('T-0002','Other ticket','','done',3,'other-project','fast','true',"
                    "null,'','',null,null,'2026-11-26T09:00:00Z','2026-11-26T12:00:00Z',"
                    "'','','','',0,'','pi','')")
        con.commit(); con.close()
        (self.reports / "T-0002.md").write_text("# T-0002 · Other ticket\n")

        os.environ["T3_DB"] = str(self.t3)
        os.environ["T3_TICKETS_DB"] = str(self.tickets)
        os.environ["T3_REPORTS_DIR"] = str(self.reports)


class ExportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fx = Fixture()
        for name in ("sync_t3", "check_vault"):
            sys.modules.pop(name, None)
        self.sync_mod = load("sync_t3", "tools/sync_t3.py")
        self.check_mod = load("check_vault", "tools/check_vault.py")

    def test_writes_project_thread_ticket_and_report(self) -> None:
        stats = self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        self.assertGreaterEqual(stats["written"], 4)
        project = self.fx.vault / "10 Projects/t3-workflow/t3-workflow Index.md"
        self.assertTrue(project.exists())
        threads = list((self.fx.vault / "10 Projects/t3-workflow").glob("2026-11-27*.md"))
        self.assertEqual(len(threads), 1)
        text = threads[0].read_text()
        self.assertIn('thread_id: "thread-1"', text)
        self.assertIn("please fix it", text)
        self.assertIn("fixed, tests pass", text)
        self.assertTrue((self.fx.vault / "10 Projects/t3-workflow/Tickets/t3-workflow T-0001.md").exists())
        self.assertTrue((self.fx.vault / "10 Projects/t3-workflow/Reports/Report t3-workflow T-0001.md").exists())

    def test_project_filter_matches_projects_and_threads(self) -> None:
        con = self.sync_mod.t3_connection()
        try:
            self.assertEqual(len(self.sync_mod.t3_threads(con, 50, "other")), 1)
            self.assertEqual(len(self.sync_mod.t3_threads(con, 50, "t3-workflow")), 1)
        finally:
            con.close()

    def test_filtered_sync_keeps_threads_of_that_project(self) -> None:
        stats = self.sync_mod.sync(self.fx.vault, "other", 50, dry_run=False)
        self.assertEqual(stats["projects"], 1)
        self.assertEqual(stats["threads"], 1)
        self.assertTrue(list((self.fx.vault / "10 Projects/other-project").glob("2026-11-26*.md")))

    def test_report_follows_its_ticket_project(self) -> None:
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        self.assertTrue((self.fx.vault / "10 Projects/t3-workflow/Reports/Report t3-workflow T-0001.md").exists())
        self.assertTrue((self.fx.vault / "10 Projects/other-project/Reports/Report other-project T-0002.md").exists())

    def test_ticket_ids_are_qualified_by_project(self) -> None:
        con = sqlite3.connect(self.fx.tickets)
        con.execute("insert into tickets values "
                    "('T-0001','Same id elsewhere','', 'done',1,'other-project','fast','true',"
                    "null,'','',null,null,'2026-11-26T09:00:00Z','2026-11-26T12:00:00Z','','','','',0,'','pi','')")
        con.commit(); con.close()
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        self.assertTrue((self.fx.vault / "10 Projects/t3-workflow/Tickets/t3-workflow T-0001.md").exists())
        self.assertTrue((self.fx.vault / "10 Projects/other-project/Tickets/other-project T-0001.md").exists())
        errors, _ = self.check_mod.check(self.fx.vault)
        self.assertEqual(errors, [])

    def test_deleted_ticket_with_a_report_is_archived_not_deleted(self) -> None:
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        con = sqlite3.connect(self.fx.tickets)
        con.execute("delete from tickets where id = 'T-0002'")
        con.commit(); con.close()
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        self.assertFalse((self.fx.vault / "10 Projects/other-project/Tickets/other-project T-0002.md").exists())
        self.assertTrue((self.fx.vault / "40 Archive/10 Projects/other-project/Tickets/other-project T-0002.md").exists())
        # Tanpa baris tiket, proyek report tidak diketahui; fallback ke t3-workflow.
        self.assertTrue((self.fx.vault / "10 Projects/t3-workflow/Reports/Report t3-workflow T-0002.md").exists())

    def test_reactivated_ticket_removes_its_archived_twin(self) -> None:
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        archived = self.fx.vault / "40 Archive/10 Projects/t3-workflow/Tickets/t3-workflow T-0001.md"
        archived.parent.mkdir(parents=True, exist_ok=True)
        archived.write_text("---\ntype: \"ticket\"\nticket: \"T-0001\"\nproject: \"t3-workflow\"\n"
                            "generated: true\n---\nold copy\n")
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        self.assertFalse(archived.exists())

    def test_second_run_is_idempotent(self) -> None:
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        stats = self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        self.assertEqual(stats["written"], 0)

    def test_manifest_is_not_rewritten_when_counts_match(self) -> None:
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        manifest = self.fx.vault / "90 Meta/_sync.json"
        first = manifest.read_text()
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        self.assertEqual(first, manifest.read_text())

    def test_manual_note_is_never_overwritten(self) -> None:
        target = self.fx.vault / "10 Projects/t3-workflow/t3-workflow Index.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("# my own index\n")
        stats = self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        self.assertIn(str(target), stats["skipped_manual"])
        self.assertEqual(target.read_text(), "# my own index\n")

    def test_vanished_source_is_archived_not_deleted(self) -> None:
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        con = sqlite3.connect(self.fx.t3)
        con.execute("update orchestration_v2_projection_threads set deleted_at = '2026-11-28' where thread_id='thread-2'")
        con.commit(); con.close()
        stats = self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        self.assertGreaterEqual(stats.get("archived", 0), 1)
        archived = list((self.fx.vault / "40 Archive/10 Projects/other-project").glob("2026-11-26*.md"))
        self.assertEqual(len(archived), 1)
        self.assertIn("deleted_in_source: true", archived[0].read_text())
        self.assertFalse(list((self.fx.vault / "10 Projects/other-project").glob("2026-11-26*.md")))

    def test_limit_does_not_archive_threads_outside_it(self) -> None:
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        before = sorted(p.name for p in (self.fx.vault / "10 Projects").rglob("2026-11-2*.md"))
        self.sync_mod.sync(self.fx.vault, None, 1, dry_run=False)
        after = sorted(p.name for p in (self.fx.vault / "10 Projects").rglob("2026-11-2*.md"))
        self.assertEqual(before, after)
        self.assertFalse(list((self.fx.vault / "40 Archive").rglob("*.md")))

    def test_missing_database_never_archives(self) -> None:
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        real = self.sync_mod.T3_DB
        self.sync_mod.T3_DB = self.fx.tmp / "missing.sqlite"
        try:
            stats = self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        finally:
            self.sync_mod.T3_DB = real
        self.assertEqual(stats.get("archived", 0), 0)
        self.assertTrue(list((self.fx.vault / "10 Projects").rglob("2026-11-27*.md")))

    def test_purge_deletes_instead_of_archiving(self) -> None:
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        con = sqlite3.connect(self.fx.t3)
        con.execute("update orchestration_v2_projection_threads set deleted_at = '2026-11-28' where thread_id='thread-2'")
        con.commit(); con.close()
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False, purge=True)
        self.assertFalse(list((self.fx.vault / "40 Archive").rglob("2026-11-26*.md")))

    def test_vault_passes_the_checker(self) -> None:
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        errors, _ = self.check_mod.check(self.fx.vault)
        self.assertEqual(errors, [])

    def test_settled_thread_carries_the_property(self) -> None:
        self.sync_mod.sync(self.fx.vault, None, 50, dry_run=False)
        notes = list((self.fx.vault / "10 Projects/t3-workflow").glob("2026-11-27*.md"))
        text = notes[0].read_text()
        self.assertIn("settled: true", text)
        self.assertIn('settled_at: "2026-11-27T12:00:00Z"', text)

    def test_checker_flags_secrets_and_symlink_escape(self) -> None:
        secret = self.fx.vault / "10 Projects/leak.md"
        secret.parent.mkdir(parents=True, exist_ok=True)
        # Token palsu dirakit saat runtime: literal di sumber akan ditandai secret scanning.
        fake_token = "123456789:" + "A" * 30
        secret.write_text(f"token {fake_token}\n")
        outside = self.fx.tmp / "outside.md"
        outside.write_text("outside\n")
        (self.fx.vault / "10 Projects/link.md").symlink_to(outside)
        errors, _ = self.check_mod.check(self.fx.vault)
        self.assertTrue(any("kemungkinan rahasia" in e for e in errors))
        self.assertTrue(any("symlink menunjuk keluar vault" in e for e in errors))

    def test_checker_flags_a_secret_in_a_root_note(self) -> None:
        # Root notes (Home.md) are generated and `brain put` notes can live anywhere in the
        # writable zones; a token must not escape the scan because of its folder.
        fake_token = "123456789:" + "B" * 30
        (self.fx.vault / "Home.md").write_text(f"# Home\n\ntoken {fake_token}\n")
        errors, _ = self.check_mod.check(self.fx.vault)
        self.assertTrue(any("kemungkinan rahasia" in e for e in errors))

    def test_checker_ignores_code_that_looks_like_links(self) -> None:
        (self.fx.vault / "Code Note.md").write_text(
            "# Code\n\n```bash\nif [[ -e \"$V\" ]]; then echo ok; fi\n```\n\n"
            "    [[ \"$CONFIG_FILE\" != \"$RUNTIME_DIR\"/* ]]\n\n"
            "Inline `[[ :space: ]]` also stays out.\n\nReal link: [[Code Note]]\n"
        )
        errors, _ = self.check_mod.check(self.fx.vault)
        self.assertEqual(errors, [])

    def test_checker_reports_broken_links_and_duplicates(self) -> None:
        (self.fx.vault / "A.md").write_text("[[Missing Note]]\n")
        (self.fx.vault / "B.md").write_text("[[A]]\n")
        (self.fx.vault / "sub").mkdir()
        (self.fx.vault / "sub/A.md").write_text("duplicate name\n")
        errors, _ = self.check_mod.check(self.fx.vault)
        self.assertTrue(any("tautan rusak" in e for e in errors))
        self.assertTrue(any("nama ganda" in e for e in errors))

    def test_checker_accepts_every_documented_link_form(self) -> None:
        # obsidian-links: `[[Note]]` == `[[Note.md]]`; a folder path and an attachment
        # filename are valid targets too. None of them may count as a broken link.
        (self.fx.vault / "Linked Note.md").write_text("# Target\n")
        (self.fx.vault / "diagram.png").write_bytes(b"\x89PNG\r\n")
        (self.fx.vault / "assets").mkdir()
        (self.fx.vault / "assets/diagram.png").write_bytes(b"\x89PNG\r\n")
        (self.fx.vault / "Source Note.md").write_text(
            "[[Linked Note]] [[Linked Note.md]] [[Linked Note#heading]] "
            "[[10 Projects/Linked Note]] [[10 Projects/Linked Note.md]] "
            "[[diagram.png]] [[assets/diagram.png]] [[#local heading]]\n"
        )
        errors, _ = self.check_mod.check(self.fx.vault)
        self.assertEqual(errors, [])

    def test_checker_warns_on_case_only_duplicate_names(self) -> None:
        # A vault synced to a case-insensitive filesystem cannot hold both.
        (self.fx.vault / "Note.md").write_text("one\n")
        (self.fx.vault / "note.md").write_text("two\n")
        errors, warnings = self.check_mod.check(self.fx.vault)
        self.assertEqual(errors, [])
        self.assertTrue(any("beda huruf besar/kecil" in w for w in warnings))


if __name__ == "__main__":
    unittest.main(verbosity=2)
