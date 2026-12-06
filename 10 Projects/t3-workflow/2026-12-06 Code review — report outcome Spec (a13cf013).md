---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A2c11cd88-c169-42a0-b68a-b780fda5aee9%3Adelegate-task%3Aa13cf013-af4c-4a16-aa10-b8fef5de43d5"
project: "t3-workflow"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-06T01:20:04.289Z"
updated: "2026-12-06T01:52:40.444Z"
source: "t3"
generated: true
---

# Code review — report outcome Spec

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-06 01:20 · user

Act as the review sub-agent for this task.

Spec-axis code review of the report-outcome implementation. Read-only; no subagents.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-report
Fixed point: 73059f6
HEAD: 3b60526980987fa7d0d2045042f381b92880ab2a
Diff: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-report/.superpowers/sdd/SPEC-report-outcome/review-73059f6..3b60526.diff

Spec: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-report/spec/SPEC-report-outcome.md
Research: docs/report-outcome-research.md
User request: T-0001/T-0002 reports must expose per-run agent result/recommendations, branch/PR, changed files/deliverables, and remain evidence-safe; backfill old tickets.

Report: missing/partial requirements, unrequested behavior, and implementations that look wrong. Quote spec line for each. Check T-0001 run1 survives run6, empty states, escaping, no stale run, backfill. Under 400 words.

### 2026-12-06 01:20 · assistant

I'll start by reading the spec, research doc, and diff.

### 2026-12-06 01:22 · assistant

**Verified working:** live backfill is real — T-0001 stores runs 1–6 (run 1 = 9,891 chars survives run 6), 16 files incl. `docs/research/V5_SCOPE.md`, compare link; T-0002 3 runs/17 files incl. the three V5 docs. Per-run grouping, run-order, user/reviewer exclusion, escaped Markdown (`test_board.py:1107+`), explicit empty states, `make check` green.

**Missing / partial**

1. No total cap. Spec assumption 6: *"Each run outcome is bounded (for example 16 KiB per run and 64 KiB total)"*. `store.format_dev_outcomes`… actually `record_dev_outcomes` truncates per run only (`MAX_OUTCOME_CHARS = 16000`); nothing bounds the sum. T-0001 alone is 18.9 KB, so this is untested damage waiting for a chatty ticket.

2. No-compare-URL text absent. Spec: *"if `pr_url` is empty, show the branch only and say no compare URL was recorded"*. `_deliverable_section` and the markdown `report()` emit the branch and nothing else; grep for "compare URL" returns zero. No test covers it.

3. No thread link. Spec: *"a thread link is offered for the full text"*. `report(t3_link=…)` is still never passed by any caller; Result shows only the opaque `mcp:…` id from Summary.

4. Run 1 can still be lost. Success criteria: *"A reader must never hide an earlier run behind the latest one"*. `watcher.sync_threads` now fetches `messages=100`, and t3's own help says `--messages` is *"How many of the latest messages to print"* — total, not per run. `MAX_RUNS = 100` in `outcomes.py` is misnamed; a >100-message thread silently drops its first run, which is the exact T-0001 failure mode.

5. "Unknown" rendered as "none". Spec: *"If the ticket released with no changes, state 'No files changed; this ticket produced no release commit'"*. That sentence is also emitted for never-released tickets and for backfill runs where `project_root`/`git rev-parse` failed (`outcomes.git_change_set` returns `("", [], "")`). That asserts a fact the store does not know — contradicting *"Never … hide unavailable data behind an empty section"*. A distinct unavailable state is needed.

6. Summary count without totals. Spec: *"**Changed files** count (for example `16 files, +792/−56`)"*. T-0001.md:10 reads `**Changed files**: 16`; the +/− totals live only in the Deliverables `<pre>`.

**Unrequested:** `sync_threads` now pulls 100 messages per non-done ticket per loop (was 1) — a recurring T3 cost, not in the spec. `write_pr_body` gained compare link + change list (spec only diagnosed it). `REPORT_FACTS` gained `"Branch"/"Changed files"` but the tuple is unused.

**Test gaps:** browser smoke never asserts the new tabs/compare link (spec Testing Strategy); no test for the 64 KiB cap or the missing-link sentence.


## Links

- Back to [[t3-workflow Index]]
