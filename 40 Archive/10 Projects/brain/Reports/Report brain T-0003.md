---
type: "report"
ticket: "T-0003"
project: "brain"
source: "t3-workflow"
generated: true
deleted_in_source: true
archived_at: "2026-12-05T03:00:40Z"
---

# T-0003 · Brain Research

- **Status**: `done`
- **Project**: brain
- **Model profile**: fast
- **Priority**: 1
- **Created**: 2026-11-28T08:58:17.861193+00:00
- **Updated**: 2026-11-28T09:30:17.184935+00:00
- **Thread**: `mcp:dc80cd16-bca0-4965-a56b-8df2b39eab2e`

## Test command

```bash
make check
```

## Description

research the now setup of this repo, you can do like research from internet and check if the now repo was good enough or need some improvement, and at the end if need improve, improve it based on the best practices method ya

## Evidence and notes

release: pushed ticket/t-0003-brain-research to origin

### Test evidence

```
[PASS] 2026-11-28T09:24:11.393198+00:00
python3 tools/check_vault.py --vault .

355 catatan · 0 error · 0 peringatan
```

## Independent review

- **Verdict**: `ACCEPT`
- **Reviewer**: pi / opencode-go/deepseek-v4.1-flash
- **Review thread**: `mcp:c033f178-e49f-4fc4-a9ec-d3c54d72dbd9`
- **Attempt**: accept · first attempt
- **Started**: 2026-11-28T09:26:12.437776+00:00
- **Finished**: 2026-11-28T09:30:14.379621+00:00

### Findings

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

## History

| Time | Event | Detail |
|---|---|---|
| 2026-11-26T16:46:19 | created | status=backlog profile=- |
| 2026-11-27T14:17:47 | moved | backlog → ready |
| 2026-11-27T14:17:48 | moved | ready → backlog |
| 2026-11-28T06:35:18 | report | /home/kelanach/.local/state/t3-workflow/reports/T-0003.md |
| 2026-11-28T06:35:18 | deleted | {"id": "T-0003", "title": "Contoh: pilih harness dan model", "body": "", "status": "backlog", "priority": 5, "project": "t3-workflow", "model_profile": "", "test_cmd": "", "thread_id": null, "branch": null, "pr_url": null, "claimed_at": null, "claimed_by": null, "created_at": "2026-11-26T16:46:19.061710+00:00", "updated_at": "2026-11-27T14:17:48.986365+00:00", "note": "", "proof": "", "report_path": "", "requires_approval": 0, "pr_body_path": "", "attachment_path": "", "provider": "pi", "model": "opencode-go/qwen3.8-max", "verify_thread_id": "", "verify_run_id": "", "verify_provider": "", "verify_model": "", "verify_attempt": 0, "verify_verdict": "", "verify_findings": "", "verify_started_at": "", "verify_finished_at": "", "verify_baseline": "", "dev_attempts": 0, "test_attempts": 0, "dev_run_id": ""} |
| 2026-11-28T08:58:17 | created | status=backlog profile=fast |
| 2026-11-28T08:58:36 | moved | backlog → ready |
| 2026-11-28T08:59:12 | claimed | watcher |
| 2026-11-28T08:59:13 | thread | mcp:dc80cd16-bca0-4965-a56b-8df2b39eab2e |
| 2026-11-28T09:24:11 | moved | in-progress → testing thread finished (completed) |
| 2026-11-28T09:24:11 | proof | pass |
| 2026-11-28T09:24:11 | moved | testing → review test passed |
| 2026-11-28T09:26:12 | verify-started | attempt 1 · pi/opencode-go/deepseek-v4.1-flash · run run:thread:mcp%3Ac033f178-e49f-4fc4-a9ec-d3c54d72dbd9:ordinal:1 |
| 2026-11-28T09:30:14 | verify-accept | **Verified evidence**
- `python3 -B -m unittest discover -s tests -q` → `Ran 52 tests ... OK` (matches the claimed 52; the recorded host evidence only ran `make check`).
- `make check` → `355 catatan  |
| 2026-11-28T09:30:17 | pr-body | /home/kelanach/.local/state/t3-workflow/reports/T-0003.pr.md |
| 2026-11-28T09:30:17 | branch | ticket/t-0003-brain-research |
| 2026-11-28T09:30:17 | moved | review → done release: pushed ticket/t-0003-brain-research to origin |

## Links

- Ticket: [[brain T-0003]]
- Project: [[brain Index]]
