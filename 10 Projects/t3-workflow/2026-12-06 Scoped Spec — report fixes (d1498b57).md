---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A2c11cd88-c169-42a0-b68a-b780fda5aee9%3Adelegate-task%3Ad1498b57-523e-402d-ada8-7f246036b50c"
project: "t3-workflow"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-06T01:28:47.828Z"
updated: "2026-12-06T02:01:21.063Z"
source: "t3"
generated: true
---

# Scoped Spec — report fixes

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-06 01:28 · user

Act as the review sub-agent for this task.

Scoped Spec re-review of report-outcome fixes. Read-only; no subagents.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-report
Base: 3b60526
Head: dba561f08c1fedbf8acdaef4cf7cfe0ff28ce475
Diff: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-report/.superpowers/sdd/SPEC-report-outcome/review-3b60526..dba561f.diff
Spec: spec/SPEC-report-outcome.md

Verify: 16 KiB/run + 64 KiB total, no compare URL sentence, thread link, per-run run1 preservation, unavailable vs empty change set, summary totals, backfill not erasing, and no silent capture. Cite file:line. Under 250 words.

### 2026-12-06 01:28 · assistant

I'll start by reading the spec and the diff.

### 2026-12-06 01:31 · assistant

**VERDICT: REJECT** — one spec violation remains in the release path.

**1. BLOCKER — release still records "unavailable" as "empty" (unavailable vs empty change set).**
`watcher.py:560` calls `set_release_changes` unconditionally. When `git diff base...ref` fails, `git_change_set` returns `(sha, [], "")` (`tickets/outcomes.py:93-95`), so `change_recorded=1` is stored and `tickets/store.py:1074` / `:1128` print "No files changed; this ticket produced no release commit" for a pushed commit. Backfill was fixed for exactly this (`tickets/cli.py:293-294`); release was not. Guard on `sha`/diff success, or don't set `change_recorded` on failure.

**2. Total cap drops later runs silently.** `tickets/store.py:811-812` `break`s with no notice; `tests/test_board.py:1167` only inspects `outcomes[-1]`, so runs 5+ disappear unannounced. Spec: every run, truncated *with a clear notice*.

**3. Caps are characters, not KiB.** `tickets/store.py:33-34`, `:743` use `len(str)`; a 16 000-char non-ASCII run exceeds 16 KiB bytes. The ASCII `"x"` fixture (`tests/test_board.py:1163`) cannot detect it.

**4. Backfill aborts the whole ticket on capture error.** `tickets/cli.py:288-291` `continue` skips git change-set and the report write, so a deleted thread never repairs Deliverables.

**5. Docs drift.** `docs/report-structure.md` (owning contract) lacks the missing-compare-URL sentence, `change_recorded` states and Live-thread link; only `docs/architecture.md` got the column.

**6. Minor.** Summary totals take `change_stat`'s last line; once stat is truncated at `tickets/store.py:789`, the summary reads "… truncated", not a count.

**Correct:** per-run 16k notice; run1 preserved by `run_id` upsert (`tickets/store.py:736-754`); compare sentence in HTML+Markdown; live-thread link tested; idempotent changes; `list_public` strips release detail. `make check` passes: 331 tests OK (2 skipped), 27 OK.


## Links

- Back to [[t3-workflow Index]]
