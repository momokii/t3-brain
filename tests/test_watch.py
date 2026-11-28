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
