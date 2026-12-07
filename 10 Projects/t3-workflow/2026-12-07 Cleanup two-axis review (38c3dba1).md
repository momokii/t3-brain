---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3273c8a1-66c3-43c2-a3cd-c65f6051fac2%3Adelegate-task%3A38c3dba1-b45e-4bea-92e1-a4b18803ebc1"
project: "t3-workflow"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-07T15:13:04.974Z"
updated: "2026-12-07T15:46:32.467Z"
source: "t3"
generated: true
---

# Cleanup two-axis review

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-07 15:13 · user

Act as the review sub-agent for this task.

Final two-axis review of the report-outcome cleanup. Read-only; no subagents; no edits.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow
Fixed point: 0842577
Head: e4fa8a7
Diff: `git diff 0842577..e4fa8a7`
Specs: spec/SPEC-report-outcome-cleanup.md, spec/SPEC-report-outcome.md
Standards: AGENTS.md, docs/architecture.md, docs/report-structure.md, existing tests. Baseline Fowler smells apply as judgement calls.

Report separately:
## Standards
Any hard violation (cite file:line + standard) and any baseline smell with hunk. Skip style/tooling.
## Spec
(a) missing/partial cleanup requirement, (b) unrequested behavior, (c) implemented but wrong. Quote the spec line.
Under 250 words total. Check specifically: watcher only uses capture_thread_outcomes; no-output stays in-progress; deliverable_view preserves all three renderers/empty states; no duplicate event/cap warnings; no regression to T3 read-only boundary.

### 2026-12-07 15:13 · assistant

I'll review the diff against the specs and standards.

### 2026-12-07 15:16 · assistant

## Standards

**(1) Hard: doc rule violated (AGENTS.md "schema or state machine → `docs/architecture.md`, procedures → `docs/operations.md`).** The diff changes the watcher's state machine — a `completed` thread with no assistant outcome now stays `in-progress` (`watcher.py:163-169`) — but `docs/architecture.md:149` still reads `| completed, idle | testing — the agent's work is done, now prove it |`, and `docs/operations.md:280` ("Ticket stuck `in-progress` | thread still running, or lost") omits the new cause. Only `spec/` + `docs/report-outcome-cleanup-research.md` were updated.

**(2) Smell: unbounded capture retry.** `watcher.py:161-169` records the error and `continue`s without `retry_or_block(..., limit=limit)`, so every `step()` re-reads the same unreadable thread and reprints the note; unlike the `failed`-thread branch (`:192`) there is no attempt counter. Only `limits.maxInProgressMinutes` bounds it (AGENTS.md invariant 13 spirit).

**(3) Smell: speculative field.** `deliverable_view` returns `"recorded"` (`tickets/store.py:1055`) which all three renderers ignore; it is also a `@staticmethod` hard-coding `TicketStore.changed_files` (`:1045`), so an override is bypassed.

## Spec

**(a) Partial — Testing Strategy, item 3:** "Board/release tests proving the same Deliverables facts and empty states in HTML, Markdown and the PR body." No test calls `write_pr_body` at all, so the third renderer of the shared projection is unproven.

**(b) Unrequested breadth.** Item 3 makes an *empty* read fatal; `tickets/outcomes.py:85-86` also raises when messages exist but hold no assistant text. Defensible under invariant 5, but no spec line covers it.

All four targeted checks pass: `watcher.py` imports only `capture_thread_outcomes`; no-output stays `in-progress`; all three renderers read the projection with wording only at `store.py:1050,1052`; events are `record_event_once`; T3 remains `thread show` only. `make check`: 340 + 27 tests OK.


## Links

- Back to [[t3-workflow Index]]
