---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3A47f29c99-3886-4e3e-b6f9-0d6afebf4d17"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-03T14:32:22.299Z"
provider: "pi"
created: "2026-12-03T14:31:07.699Z"
updated: "2026-12-10T14:33:07.609Z"
source: "t3"
generated: true
---

# Re-review remediation Task 3

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-03 14:31 · user

Act as the review sub-agent for this task.

Re-review remediation Task 3 fix round 1.

Findings:
1. Important — README overstates env restore in all tests; only test_board/test_backup restore. Docs must be accurate or all tests restore.
2. Important — smoke.js overflow check skipped standalone report page because it navigated to `#report` first; docs claim per-surface overflow.
3. Minor — missing Chromium exit 1 vs documented 2.
4. Minor — docs-test skip reason; attribute-order hardcoding.

Fix report appended to:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-3-report.md

Fix base a2fefd9; head 7306490b7f71a9cafc707439d002eea89a27fdb6
Diff:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/review-a2fefd9..7306490.diff

Read diff once. Do not re-run suite. Read-only; no subagents.
Return per-finding verdicts with file:line, new breakage, verdict. Under 250 words.

### 2026-12-03 14:31 · assistant

I'll start by reading the fix report and the diff.

### 2026-12-03 14:32 · assistant

**1. Important — README env restore: PARTICAL→PARTIAL (residual, Minor).**
`README.md:330-332` now correctly splits restore behaviour: `tests/test_board.py:49-54` (`keep_env`) and `tests/test_backup.py:41-56,97-119,299-307` restore; `test_flow/test_tickets/test_limits/test_release/test_verify` set `T3_REPORTS_DIR` only. Restore claim is accurate. But the new universal "every suite that overrides … points it at a temporary directory" is still false: `tests/test_backup.py:314-320` (`DefaultSourceTests`) sets `T3_REPORTS_DIR`/`T3_ATTACHMENTS_DIR` to `""`/`"   "`, resolving to production state defaults (no writes, so no data risk). One-word fix: "a temporary or blank".

**2. Important — report overflow: FIXED.**
`tests/browser/smoke.js:75-82` shared helper; `:93-94` measures standalone `/api/report/<id>?format=html` before the hash navigation; `:169` keeps board/brain. Docs `docs/browser-smoke.md:67`. No new breakage.

**3. Minor — Chromium exit 2: FIXED.**
`tests/browser/smoke.js:204-211` exits 2 with install hint; `docs/browser-smoke.md:22-23,94`. Residual: hardcoded `$HOME/.cache/t3-smoke/...` hint (pre-existing `:42`) is wrong under a custom `NODE_PATH` prefix.

**4. Minor — skip reason / attribute order: FIXED.**
`tests/test_docs.py:132-137` skips with a stated reason; existence/README assertions run before both skips (`:111-115`, `:120-129`). `tests/test_board.py:505-518` tokenises `class`; reorder/quotes pass. Residual: unquoted `class=hint` would be invisible, and `notes` still only scans `<p>`.

**Overall: APPROVE with one doc nit** (Finding 1's "temporary directory" universal). No source/CSP/CI changes; no new breakage found. Diff read once; suite not re-run.


## Links

- Back to [[t3-workflow Index]]
