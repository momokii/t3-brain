#!/usr/bin/env python3
"""Contract tests for the vault integration surface."""

from __future__ import annotations

import json
import multiprocessing
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import vault_api  # noqa: E402


def _put_worker(root: str, body: str) -> None:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    from vault_api import Vault
    Vault(root).put({"title": "Concurrent note", "source": "race", "source_id": "one",
                     "body": body})


class VaultApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for zone in ("00 Inbox", "20 Areas", "30 Resources"):
            (self.root / zone).mkdir()
        self.vault = vault_api.Vault(self.root)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def payload(self, **overrides):
        data = {
            "title": "Build cache notes",
            "source": "ci-tool",
            "source_id": "run-20261128-1",
            "body": "The build cache was cleared today.\n",
            "tags": ["ci", "infra"],
            "project": "kelanach",
            "extra": {"run_url": "https://ci.example/run/1"},
        }
        data.update(overrides)
        return data

    def test_create_and_get_by_id_and_basename(self) -> None:
        result = self.vault.put(self.payload())
        self.assertTrue(result.created)
        self.assertTrue(result.changed)
        self.assertFalse(result.committed)
        note = result.note
        self.assertTrue(note.path.exists())
        self.assertEqual(note.path.parent.name, "00 Inbox")
        self.assertEqual(note.frontmatter["source"], "ci-tool")
        self.assertEqual(note.frontmatter["source_id"], "run-20261128-1")
        self.assertEqual(note.frontmatter["schema_version"], 1)
        self.assertEqual(note.frontmatter["tags"], ["ci", "infra"])
        self.assertIn("build cache", note.body.lower())
        self.assertEqual(self.vault.get(note.frontmatter["id"]).path, note.path)
        self.assertEqual(self.vault.get(note.basename).path, note.path)
        self.assertEqual(list(note.path.parent.glob("*.tmp")), [])

    def test_update_is_idempotent_by_source_and_source_id(self) -> None:
        first = self.vault.put(self.payload())
        created = first.note.frontmatter["created"]
        second = self.vault.put(self.payload(body="Updated body.\n"))
        self.assertFalse(second.created)
        self.assertEqual(second.note.path, first.note.path)
        self.assertEqual(second.note.frontmatter["created"], created)
        self.assertIn("Updated body", second.note.body)
        self.assertEqual(len(list((self.root / "00 Inbox").glob("*.md"))), 1)

    def test_unchanged_update_does_not_rewrite(self) -> None:
        first = self.vault.put(self.payload())
        time.sleep(1.05)  # cross a timestamp boundary: the no-op must not depend on the clock
        second = self.vault.put(self.payload())
        self.assertFalse(second.created)
        self.assertFalse(second.changed)
        self.assertEqual(second.note.frontmatter["updated"], first.note.frontmatter["updated"])

    def test_duplicate_title_gets_a_unique_basename(self) -> None:
        first = self.vault.put(self.payload(source_id="a"))
        second = self.vault.put(self.payload(source_id="b"))
        self.assertNotEqual(first.note.path, second.note.path)
        self.assertNotEqual(first.note.basename, second.note.basename)
        errors, _ = vault_api.check_vault(self.root)
        self.assertEqual(errors, [])

    def test_secret_is_rejected_before_writing(self) -> None:
        with self.assertRaisesRegex(vault_api.VaultError, "rahasia"):
            self.vault.put(self.payload(body="token " + "123456789:" + "A" * 30))
        self.assertEqual(list((self.root / "00 Inbox").glob("*.md")), [])

    def test_invalid_zone_and_unknown_field_are_rejected(self) -> None:
        with self.assertRaisesRegex(vault_api.VaultError, "zona"):
            self.vault.put(self.payload(), zone="10 Projects")
        with self.assertRaisesRegex(vault_api.VaultError, "tidak dikenal"):
            self.vault.put(self.payload(owner="me"))

    def test_broken_link_rolls_back_a_new_note(self) -> None:
        with self.assertRaisesRegex(vault_api.VaultError, "vault menolak"):
            self.vault.put(self.payload(body="See [[does not exist]].\n"))
        self.assertEqual(list((self.root / "00 Inbox").glob("*.md")), [])

    def test_broken_update_restores_the_previous_body(self) -> None:
        first = self.vault.put(self.payload())
        with self.assertRaises(vault_api.VaultError):
            self.vault.put(self.payload(body="See [[does not exist]].\n"))
        self.assertEqual(vault_api.read_note(first.note.path).body, first.note.body)

    def test_generated_note_is_never_overwritten(self) -> None:
        generated = self.root / "00 Inbox" / "Generated.md"
        vault_api.atomic_write(
            generated,
            '---\ntype: "note"\ntitle: "Generated"\nsource: "ci-tool"\n'
            'source_id: "run-20261128-1"\ngenerated: true\n---\n\nold\n',
        )
        with self.assertRaisesRegex(vault_api.VaultError, "generated"):
            self.vault.put(self.payload())
        self.assertIn("old", generated.read_text())

    def test_ambiguous_ticket_lists_candidates(self) -> None:
        for project in ("t3-workflow", "e2e"):
            path = self.root / "00 Inbox" / f"{project} T-0001.md"
            vault_api.atomic_write(path, f'---\ntype: "ticket"\nticket: "T-0001"\n---\n\n{project}\n')
        with self.assertRaises(vault_api.AmbiguousError) as caught:
            self.vault.get("T-0001")
        self.assertEqual(len(caught.exception.candidates), 2)

    def test_get_matches_a_ticket_suffix_but_not_any_last_word(self) -> None:
        # The suffix rule exists for `<project> T-0001`; `brain get notes` must not
        # resolve to "Build cache notes".
        self.vault.put(self.payload())
        with self.assertRaises(vault_api.VaultError):
            self.vault.get("notes")
        ticket = self.vault.put({"title": "t3-workflow T-0001", "source": "ci-tool",
                                 "source_id": "ticket-1", "body": "ticket\n"})
        self.assertEqual(self.vault.get("T-0001").path, ticket.note.path)

    def test_extra_may_not_shadow_contract_fields(self) -> None:
        for field in ("title", "generated", "thread_id"):
            with self.assertRaisesRegex(vault_api.VaultError, "menimpa"):
                self.vault.put(self.payload(extra={field: "hijacked"}))

    def test_ticket_lookup_ignores_reports(self) -> None:
        vault_api.atomic_write(
            self.root / "00 Inbox" / "t3-workflow T-0001.md",
            '---\ntype: "ticket"\nticket: "T-0001"\n---\n\nticket\n')
        vault_api.atomic_write(
            self.root / "00 Inbox" / "Report t3-workflow T-0001.md",
            '---\ntype: "report"\nticket: "T-0001"\n---\n\nreport\n')
        matches = self.vault.tickets("T-0001")
        self.assertEqual([note.frontmatter["type"] for note in matches], ["ticket"])

    def test_search_matches_title_and_body(self) -> None:
        self.vault.put(self.payload(title="Unique cache title", body="body only\n"))
        self.assertEqual(len(self.vault.search("unique cache")), 1)
        self.assertEqual(len(self.vault.search("body only")), 1)
        self.assertEqual(self.vault.search("absent"), [])

    def test_symlinked_zone_is_rejected(self) -> None:
        outside = self.root / "outside"
        outside.mkdir()
        (self.root / "00 Inbox").rmdir()
        (self.root / "00 Inbox").symlink_to(outside)
        with self.assertRaisesRegex(vault_api.VaultError, "symlink"):
            self.vault.put(self.payload())
        self.assertEqual(list(outside.glob("*.md")), [])

    def test_list_and_graph_expose_notes_and_resolvable_links(self) -> None:
        target = self.vault.put(self.payload(title="Graph target", source_id="target"))
        source = self.vault.put(self.payload(title="Graph source", source_id="source",
                                             body="[[Graph target]]\n\n```\n[[Missing]]\n```\n"))
        rows = self.vault.summaries()
        self.assertEqual(len(rows), 2)
        graph = self.vault.graph()
        self.assertEqual(graph["stats"]["nodes"], 2)
        self.assertEqual(graph["stats"]["edges"], 1)
        self.assertEqual(graph["stats"]["unresolved"], 0)
        edge = graph["edges"][0]
        self.assertEqual(edge["source"], source.note.path.relative_to(self.root).as_posix())
        self.assertEqual(edge["target"], target.note.path.relative_to(self.root).as_posix())
        self.assertEqual(graph["nodes"][0]["zone"], "00 Inbox")

    def test_graph_reports_an_unresolved_link_without_creating_a_node(self) -> None:
        vault_api.atomic_write(
            self.root / "00 Inbox" / "Dangling.md",
            '---\ntype: "note"\ntitle: "Dangling"\n---\n\n[[Nowhere]]\n')
        graph = self.vault.graph()
        self.assertEqual(graph["stats"]["nodes"], 1)
        self.assertEqual(graph["stats"]["unresolved"], 1)

    def test_cli_list_and_graph_are_machine_readable(self) -> None:
        self.vault.put(self.payload(title="CLI target", source_id="cli-target"))
        self.vault.put(self.payload(title="CLI source", source_id="cli-source",
                                    body="[[CLI target]]\n"))
        env = dict(os.environ, BRAIN_VAULT=str(self.root))
        listed = subprocess.run([str(ROOT / "bin/brain"), "list", "--json"],
                                capture_output=True, text=True, env=env, check=True)
        rows = json.loads(listed.stdout)
        self.assertEqual(len(rows), 2)
        graphed = subprocess.run([str(ROOT / "bin/brain"), "graph", "--json"],
                                 capture_output=True, text=True, env=env, check=True)
        graph = json.loads(graphed.stdout)
        self.assertEqual(graph["stats"]["nodes"], 2)
        self.assertEqual(graph["stats"]["edges"], 1)

    def test_concurrent_writers_serialise_on_the_lock(self) -> None:
        context = multiprocessing.get_context("fork")
        bodies = ["first writer\n", "second writer\n"]
        processes = [context.Process(target=_put_worker, args=(str(self.root), body))
                     for body in bodies]
        for process in processes:
            process.start()
        for process in processes:
            process.join(timeout=20)
            self.assertEqual(process.exitcode, 0)
        files = list((self.root / "00 Inbox").glob("*.md"))
        self.assertEqual(len(files), 1)
        final = vault_api.read_note(files[0]).body
        self.assertIn(final, bodies)

    def test_symlinked_note_is_not_readable(self) -> None:
        outside = self.root / "outside.md"
        outside.write_text("outside\n")
        (self.root / "00 Inbox" / "Linked.md").symlink_to(outside)
        with self.assertRaises(vault_api.VaultError):
            self.vault.get("Linked")

    def test_commit_keeps_only_the_ingested_path(self) -> None:
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        subprocess.run(["git", "-C", str(self.root), "config", "user.email", "test@example.invalid"],
                       check=True)
        subprocess.run(["git", "-C", str(self.root), "config", "user.name", "Test"], check=True)
        (self.root / "20 Areas" / "manual.md").write_text("manual\n")
        result = self.vault.put(self.payload(), commit=True)
        self.assertTrue(result.committed)
        listing = subprocess.run(["git", "-C", str(self.root), "show", "--stat", "--oneline", "HEAD"],
                                 capture_output=True, text=True, check=True).stdout
        self.assertIn("Build cache notes", listing)
        self.assertNotIn("20 Areas/manual.md", listing)


if __name__ == "__main__":
    unittest.main(verbosity=2)
