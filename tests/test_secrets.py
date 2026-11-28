#!/usr/bin/env python3
"""No tracked file may contain a literal credential.

GitHub secret scanning flags token-shaped strings even in fixtures; this guard keeps
the repository clean at HEAD. Construct fake tokens at runtime instead of pasting one.
"""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from check_vault import SECRET  # noqa: E402


class RepositorySecretTests(unittest.TestCase):
    def test_no_literal_secret_in_tracked_files(self) -> None:
        listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"],
                                capture_output=True, timeout=60)
        paths = [p for p in listed.stdout.decode().split("\0") if p]
        self.assertGreater(len(paths), 0)
        hits = []
        for relative in paths:
            path = ROOT / relative
            if not path.is_file() or path.stat().st_size > 1_000_000:
                continue
            try:
                text = path.read_text(errors="ignore")
            except OSError:
                continue
            match = SECRET.search(text)
            if match:
                hits.append(f"{relative}: {match.group(0)[:12]}…")
        self.assertEqual(hits, [], "literal credential in tracked files: " + ", ".join(hits))


if __name__ == "__main__":
    unittest.main(verbosity=2)
