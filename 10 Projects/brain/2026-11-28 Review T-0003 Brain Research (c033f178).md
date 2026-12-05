---
type: "thread"
thread_id: "mcp:c033f178-e49f-4fc4-a9ec-d3c54d72dbd9"
project: "brain"
status: "completed"
settled: true
settled_at: "2026-12-05T02:57:55.111Z"
provider: "pi"
created: "2026-11-28T09:26:12.342Z"
updated: "2026-12-05T02:57:55.111Z"
source: "t3"
generated: true
---

# Review T-0003: Brain Research

- Project: [[brain Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 09:26 · user

You are reviewing another agent's work on ticket T-0003. You are the reviewer:
do not edit files and do not run commands that write. Judge the change, not the author.

Title: Brain Research

Ticket context:
research the now setup of this repo, you can do like research from internet and check if the now repo was good enough or need some improvement, and at the end if need improve, improve it based on the best practices method ya

Test command: make check

Recorded test result, produced by the host after the agent finished:
[PASS] 2026-11-28T09:24:11.393198+00:00
python3 tools/check_vault.py --vault .

355 catatan · 0 error · 0 peringatan

Working tree, `git status --porcelain=v1 -uall`:
M "90 Meta/Conventions.md"
 M AGENTS.md
 M Makefile
 M README.md
 M RESEARCH.md
 M REVIEW.md
 M bin/brain
 M docs/contract.md
 M tests/test_api.py
 M tests/test_brain.py
 M tests/test_watch.py
 M tools/check_vault.py
 M tools/sync_t3.py
 M tools/vault_api.py
 M tools/watch.py
?? .gitattributes
?? .github/workflows/ci.yml
?? systemd/brain-sync.service
?? systemd/brain-sync.timer

Diff against HEAD, `git diff HEAD`:
diff --git a/90 Meta/Conventions.md b/90 Meta/Conventions.md
index 76ffd6b..e9bf4c0 100644
--- a/90 Meta/Conventions.md	
+++ b/90 Meta/Conventions.md	
@@ -19,8 +19,9 @@ generated: false
 ## Naming
 
 - Manual notes: **Title Case**, one idea per note, e.g. `Home Lab Decisions.md`.
-- Generated notes: `<date> <title> (<short id>).md` for threads, `T-0001.md` for tickets,
-  `Report T-0001.md` for reports, `<project> Index.md` for project indexes.
+- Generated notes: `<date> <title> (<short id>).md` for threads, `<project> T-0001.md` for tickets,
+  `Report <project> T-0001.md` for reports, `<project> Index.md` for project indexes. Ticket ids repeat
+  across projects, so the project is part of the basename.
 - A generated file starts with `generated: true` in its frontmatter. The exporter never overwrites a
   file without that marker, so a manual note wins over a generated one.
 
@@ -28,6 +29,9 @@ generated: false
 
 - Use `[[wikilinks]]`; **basenames must be unique** across the vault, because Obsidian resolves links
   by name. The exporter appends a short id to thread notes for that reason.
+- `[[Note]]`, `[[Note.md]]`, `[[Folder/Note]]` and `[[Folder/Note.md]]` are equivalent; `make check`
+  accepts all four, and an attachment is linked by its filename (`[[diagram.png]]`).
+- Avoid the characters Obsidian treats as link syntax: `# | ^ : %% [[ ]]` — the exporter replaces them.
 - Link down to details, and back up to the index: every note should be reachable from a project index.
 
 ## Frontmatter
diff --git a/AGENTS.md b/AGENTS.md
index 37c267c..24e6662 100644
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -10,7 +10,8 @@ Rules for agents editing this vault or its tools. Read `README.md` for usage and
 2. **Manual notes win.** `write()` refuses to overwrite a file without `generated: true`. A manual note
    at a generated path survives every sync.
 3. **Basenames must be unique.** Obsidian resolves `[[links]]` by name, so a duplicate silently points at
-   the wrong note. The checker fails on duplicates.
+   the wrong note. The checker fails on duplicates and warns when two names differ only in letter case
+   (the vault may be synced to a case-insensitive filesystem).
 4. **Prune only on a full sync, and archive by default.** Never prune when the source database is
    unavailable or when a note merely falls outside `--limit`. With `--project`, the keep set contains one
    project; pruning there would archive the rest of the vault. A generated note whose source vanished
@@ -18,7 +19,8 @@ Rules for agents editing this vault or its tools. Read `README.md` for usage and
 5. **A failed push is a failure.** The watcher retries three times and exits non-zero, so `OnFailure`
    alerts; never let the local repository drift ahead of the remote silently.
 6. **The watcher verifies before it commits.** Broken links, duplicate basenames, secret patterns 

… (dipotong, 51898 karakter)

### 2026-11-28 09:29 · assistant

**Verified evidence**

- `python3 -B -m unittest discover -s tests -q` → `Ran 52 tests ... OK` (matches the claimed 52; the recorded host evidence only ran `make check`).
- `make check` → `355 catatan · 0 error · 0 peringatan`, identical to the recorded result.
- Working tree after review unchanged (no edits, no repo writes).
- Ticket intent is met: `RESEARCH.md` §Setup audit (decisions 26–34) and `REVIEW.md` Round 7 are source-backed, each fix has a regression test, and the generated zones (`10 Projects/`) were not hand-edited.

**Findings (non-blocking)**

1. `RESEARCH.md:169` cites `[systemd-timer]` for the `Persistent=` claim, but the definition only exists in `README.md:357`; `RESEARCH.md`'s own Sources block (lines 114–121) has no entry for it. The "each item was checked against the source" section is therefore not self-contained, and `[systemd-timer]` was already dangling at `RESEARCH.md:65` before this change.
2. `tests/test_brain.py:289` does not actually exercise the vault-relative-path branch: `Linked Note.md` lives at the fixture's vault root, so `[[10 Projects/Linked Note]]` resolves through the basename fallback in `tools/check_vault.py:86-88`, not through `paths`. `[[#local heading]]` on the same line is a no-op because `LINK` (`tools/check_vault.py:37`) requires a non-`#` character after `[[`. The `paths` branch is untested.
3. `tools/check_vault.py:84-89` still reports `[[Folder/diagram.png]]` as broken: `paths` strips the extension (`check_vault.py:120`) and `files` holds only basenames (`:121`), so the folder-qualified attachment form falls through, even though the module docstring claims links resolve "by vault-relative path, with or without the `.md` extension". No current note uses that form (`make check` is clean), so this is a latent false positive, not a regression.
4. `tools/watch.py:266` ignores the result of `git("add", ...)`. Because `git()` now converts a timeout into `(124, …)` instead of raising, a timed-out `add` followed by a successful, empty `diff --cached` makes the run report success (`:270-271`) without committing. Rare, but it is the same class of silent failure the audit set out to remove.
5. `tools/watch.py:118` treats any `sqlite3.Error` in `ticket_activity` as "database unavailable", so schema drift (e.g. a renamed `project` column) would silently disable the stale-ticket feed rather than surface. I checked the live DB: `tickets.project` exists, so the current query (`:107`) is correct.
6. `tools/watch.py:289` hardcodes "3 percobaan" while the count comes from `PUSH_RETRY_DELAYS` (`:42`); changing the tuple makes the message lie. Cosmetic.

**Assessment**

The core audit findings are real and verified: the link-form false positive, the `Persistent=`/`OnCalendar=` mismatch, the uncaught `TimeoutExpired`, the unscanned `Home.md`/root notes, the uncommitted `40 Archive/` and `Home.md`, and the stale `[[T-0001]]` status link are all fixed with matching tests, and the pathspec-based commit genuinely leaves foreign staged work alone (test proves it). The findings above are documentation/test-coverage gaps and edge cases, not failures of the ticket.

VERDICT: ACCEPT


## Links

- Back to [[brain Index]]
