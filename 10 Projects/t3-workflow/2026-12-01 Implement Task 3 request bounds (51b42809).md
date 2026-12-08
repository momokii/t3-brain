---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A12072e6a-584b-4db8-b2c8-7ebda381edcc%3Adelegate-task%3A51b42809-8a36-447f-824f-60cdc8cbfa17"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-01T16:00:53.462Z"
provider: "pi"
created: "2026-12-01T15:53:16.187Z"
updated: "2026-12-08T16:01:18.861Z"
source: "t3"
generated: true
---

# Implement Task 3: request bounds

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-01 15:53 · user

Act as the implementation sub-agent for this task.

You are implementing Task 3: Bound request bodies and serialize watcher runs.

Read your task brief first — it is your requirements, with exact values to use verbatim:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-3-brief.md

Context: t3-workflow on branch hardening/production-readiness, Python 3.12 stdlib only. Task 1 added release docs, Task 2 added backup code; neither changes the board. Work from:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening

Global constraints: stdlib only; no new dependencies; existing security headers/CSP unchanged; tests hermetic and must not start a real watcher; `make check` green before commit; conventional commit. Do not touch backup, docs, CSP/page, or watcher logic. Do not spawn subagents.

TDD seam: HTTP routes and `_payload()` via `tests/test_board.BoardApiTests`, plus the manual `Handler.watcher_lock`. Write the failing tests first where feasible. Keep the existing rate limit and auth order.

Report file:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-3-report.md

Report back ONLY: status, commits, one-line test summary, concerns, report path.

### 2026-12-01 15:53 · assistant

I'll start by reading the task brief and exploring the working directory.

### 2026-12-01 15:57 · assistant

Now I'll add the failing tests first (TDD).

### 2026-12-01 15:57 · assistant

Now the implementation:

### 2026-12-01 16:00 · assistant

**Status:** DONE

**Commits:** `e8fa36e fix(board): bound request bodies and serialize watcher runs` (on `hardening/production-readiness`)

**Tests:** `make check` exit 0 — 256 tests OK (skipped=2) + bridge 27 OK; `python3 -m unittest tests.test_board -v` 89 tests OK; 6 new tests were red before the fix.

**Concerns:** `docs/api.md`/`docs/agent-setup.md` still describe the old body/watcher behaviour — the brief's "do not touch docs" blocked updating them (flagged in the report as follow-up). Also: `Handler.timeout` bounds socket I/O only, not handler wall-clock; chunked bodies without `Content-Length` are now `400`, not supported.

**Report:** `/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-3-report.md`


## Links

- Back to [[t3-workflow Index]]
