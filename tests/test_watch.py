#!/usr/bin/env python3
"""Status generation and the lookup CLI."""

from __future__ import annotations

import importlib.util
import os
import subprocess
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


class WatchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="watch-"))
        self.vault = self.tmp / "vault"
        (self.vault / "10 Projects/p").mkdir(parents=True)
        (self.vault / "90 Meta").mkdir(parents=True)
        note = self.vault / "10 Projects/p/2026-11-28 Fix things (abcd1234).md"
        note.write_text(
            '---\ntype: "thread"\nthread_id: "thread-1"\nproject: "p"\nstatus: "running"\n'
            'generated: true\n---\n\n# Fix things\n'
        )
        self.watch = load("watch", "tools/watch.py")

    def test_thread_links_reads_quoted_frontmatter(self) -> None:
        links = self.watch.thread_links(self.vault)
        self.assertEqual(links["thread-1"], "[[2026-11-28 Fix things (abcd1234)]]")

    def test_status_links_running_threads(self) -> None:
        t3 = {"available": True, "counts": {"running": 1, "completed": 2},
              "running": [{"thread_id": "thread-1", "title": "Fix things", "project": "p"}]}
        tickets = {"available": True, "counts": {"done": 1}, "pending": 0, "stale": [], "limit": 180}
        harness = {"pi": 3, "opencode": 1}
        path = self.watch.write_status(self.vault, t3, tickets, harness, None)
        text = path.read_text()
        self.assertIn("## Services", text)
        self.assertIn("[[2026-11-28 Fix things (abcd1234)]]", text)
        self.assertIn("| `running` | 1 |", text)
        self.assertIn("| Pi | 3 |", text)

    def test_status_is_not_rewritten_when_content_is_same(self) -> None:
        import time

        t3 = {"available": True, "counts": {"running": 1}, "running": []}
        tickets = {"available": True, "counts": {"done": 1}, "pending": 0, "stale": [], "limit": 180}
        harness = {"pi": 1, "opencode": 0}
        path = self.watch.write_status(self.vault, t3, tickets, harness, None)
        first = path.read_text()
        time.sleep(1.1)
        self.watch.write_status(self.vault, t3, tickets, harness, None)
        self.assertEqual(first, path.read_text())

    def test_commit_touches_only_generated_paths(self) -> None:
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.vault)], check=True)
        subprocess.run(["git", "-C", str(self.vault), "config", "user.email", "t@example.com"], check=True)
        subprocess.run(["git", "-C", str(self.vault), "config", "user.name", "T"], check=True)
        (self.vault / "tools").mkdir()
        (self.vault / "tools/code.py").write_text("print('changed')\n")
        self.watch.commit(self.vault, push=False)  # komit pertama
        # Setelah komit pertama, ubah hanya kode lalu jalankan commit lagi.
        (self.vault / "tools/code.py").write_text("print('changed again')\n")
        ok, result = self.watch.commit(self.vault, push=False)
        self.assertTrue(ok)
        self.assertIn("tidak ada perubahan generated", result)
        status = subprocess.run(["git", "-C", str(self.vault), "status", "--porcelain"],
                                capture_output=True, text=True).stdout
        self.assertIn("tools/", status)  # folder kode tetap belum di-commit

    def test_status_links_a_stale_ticket_by_its_qualified_name(self) -> None:
        # Ticket notes are `<project> T-0001`; a bare [[T-0001]] would be a broken link
        # and the watcher refuses to commit a vault that fails the checker.
        t3 = {"available": True, "counts": {}, "running": []}
        tickets = {"available": True, "counts": {"in-progress": 1}, "pending": 0,
                   "limit": 180,
                   "stale": [{"id": "T-0001", "title": "Slow ticket",
                              "project": "t3-workflow", "since": "2026-11-28T10:00:00Z"}]}
        path = self.watch.write_status(self.vault, t3, tickets, {"pi": 0, "opencode": 0}, None)
        text = path.read_text()
        self.assertIn("[[t3-workflow T-0001]]", text)
        self.assertNotIn("[[T-0001]]", text)

    def test_commit_leaves_a_foreign_staged_change_alone(self) -> None:
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.vault)], check=True)
        subprocess.run(["git", "-C", str(self.vault), "config", "user.email", "t@example.com"], check=True)
        subprocess.run(["git", "-C", str(self.vault), "config", "user.name", "T"], check=True)
        (self.vault / "tools").mkdir()
        (self.vault / "tools/code.py").write_text("print('v1')\n")
        self.watch.commit(self.vault, push=False)
        # Someone stages a code change by hand; the sync must not commit it.
        (self.vault / "tools/code.py").write_text("print('v2')\n")
        subprocess.run(["git", "-C", str(self.vault), "add", "tools/code.py"], check=True)
        note = self.vault / "10 Projects/p/2026-11-28 Fix things (abcd1234).md"
        note.write_text(note.read_text() + "\nnew transcript line\n")
        ok, result = self.watch.commit(self.vault, push=False)
        self.assertTrue(ok)
        self.assertIn("commit", result)
        status = subprocess.run(["git", "-C", str(self.vault), "status", "--porcelain"],
                                capture_output=True, text=True).stdout
        self.assertIn("A  tools/code.py", status)
        committed = subprocess.run(
            ["git", "-C", str(self.vault), "show", "--name-only", "--pretty=format:", "HEAD"],
            capture_output=True, text=True).stdout
        self.assertNotIn("tools/code.py", committed)

    def test_commit_includes_the_archive_and_the_generated_home(self) -> None:
        # Pruned notes and Home.md are generated too; if the watcher never stages them
        # the "durable" archive stays untracked and a fresh clone loses it.
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.vault)], check=True)
        subprocess.run(["git", "-C", str(self.vault), "config", "user.email", "t@example.com"], check=True)
        subprocess.run(["git", "-C", str(self.vault), "config", "user.name", "T"], check=True)
        archived = self.vault / "40 Archive/10 Projects/p/vanished note.md"
        archived.parent.mkdir(parents=True)
        archived.write_text('---\ntype: "thread"\ngenerated: true\n---\n\ngone\n')
        (self.vault / "Home.md").write_text(
            '---\ntype: "index"\nsource: "t3"\ngenerated: true\n---\n\n# Home\n')
        ok, result = self.watch.commit(self.vault, push=False)
        self.assertTrue(ok, result)
        tracked = subprocess.run(["git", "-C", str(self.vault), "ls-files"],
                                 capture_output=True, text=True).stdout
        self.assertIn("40 Archive/10 Projects/p/vanished note.md", tracked)
        self.assertIn("Home.md", tracked)

    def test_a_timed_out_push_is_reported_not_raised(self) -> None:
        # `git push` on a dead link used to raise TimeoutExpired and kill the unit with a
        # traceback, before the retry loop ran. It must return a failed result instead.
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.vault)], check=True)
        subprocess.run(["git", "-C", str(self.vault), "config", "user.email", "t@example.com"], check=True)
        subprocess.run(["git", "-C", str(self.vault), "config", "user.name", "T"], check=True)
        bare = self.tmp / "bare.git"
        subprocess.run(["git", "init", "-q", "--bare", str(bare)], check=True)
        subprocess.run(["git", "-C", str(self.vault), "remote", "add", "origin", str(bare)], check=True)
        self.watch.commit(self.vault, push=False)
        note = self.vault / "10 Projects/p/2026-11-28 Fix things (abcd1234).md"
        note.write_text(note.read_text() + "\nsecond line\n")

        real_run, real_delays = self.watch.subprocess.run, self.watch.PUSH_RETRY_DELAYS
        attempts = []

        def fake_run(command, **kwargs):
            if command[-1] == "push":
                attempts.append(command)
                raise self.watch.subprocess.TimeoutExpired(command, 120)
            return real_run(command, **kwargs)

        self.watch.subprocess.run = fake_run
        self.watch.PUSH_RETRY_DELAYS = (0, 0, 0)
        try:
            ok, message = self.watch.commit(self.vault, push=True)
        finally:
            self.watch.subprocess.run = real_run
            self.watch.PUSH_RETRY_DELAYS = real_delays
        self.assertFalse(ok)
        self.assertEqual(len(attempts), 3)
        self.assertIn("push gagal setelah 3 percobaan", message)

    def test_commit_returns_a_result_pair_when_nothing_is_generated(self) -> None:
        # `commit` is unpacked as (ok, message); a bare string would crash the unit.
        empty = self.tmp / "empty"
        empty.mkdir()
        ok, message = self.watch.commit(empty, push=False)
        self.assertTrue(ok)
        self.assertIn("tidak ada jalur generated", message)

    def test_lookup_search_and_thread(self) -> None:
        env = dict(os.environ, BRAIN_VAULT=str(self.vault))
        search = subprocess.run([str(ROOT / "bin/brain"), "search", "Fix things"],
                                capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(search.returncode, 0)
        self.assertIn("Fix things", search.stdout)
        thread = subprocess.run([str(ROOT / "bin/brain"), "thread", "thread-1"],
                                capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(thread.returncode, 0)
        self.assertIn("2026-11-28 Fix things", thread.stdout)

    def test_lookup_reports_missing(self) -> None:
        env = dict(os.environ, BRAIN_VAULT=str(self.vault))
        missing = subprocess.run([str(ROOT / "bin/brain"), "ticket", "T-9999"],
                                 capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(missing.returncode, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
