---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A12072e6a-584b-4db8-b2c8-7ebda381edcc%3Adelegate-task%3A554357b0-28ac-4f68-8a40-b1d836e89e62"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-01T16:03:15.776Z"
provider: "pi"
created: "2026-12-01T16:01:11.180Z"
updated: "2026-12-08T16:03:18.909Z"
source: "t3"
generated: true
---

# Review Task 3: request bounds

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-01 16:01 · user

Act as the review sub-agent for this task.

You are reviewing one task's implementation: spec compliance and quality. Task-scoped only; broad review later.

## What Was Requested
Read the task brief:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-3-brief.md

Global constraints:
- Python 3.12 stdlib only; no new dependencies.
- Existing auth/rate-limit order and security headers unchanged.
- Tests hermetic; no real watcher process; `make check` green.
- No changes to backup, docs, CSP/page, or watcher logic.

## What the Implementer Claims They Built
Read:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-3-report.md

## Diff Under Review
Base: 6170cb4
Head: e8fa36e81e72aaab5c866c26524e3df2f64e6b84
Diff file:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/review-6170cb4..e8fa36e.diff

Read the diff once. Do not re-run the suite; use the report's evidence. Inspect outside the diff only for a concrete named risk. Read-only. Do not spawn subagents.

Return:
### Spec Compliance (✅/❌/⚠️ with file:line)
### Strengths
### Issues (Critical / Important / Minor, each with file:line)
### Assessment (Task quality: Approved | Needs fixes; reasoning)

Under 400 words.

### 2026-12-01 16:01 · assistant

I'll read the brief, report, and diff.

### 2026-12-01 16:03 · assistant

### Spec Compliance
- ✅ `timeout = 30`, `max_json_bytes = 1_000_000` — `board/server.py:395,399`
- ✅ Missing / negative / non-integer `Content-Length` → `400` — `board/server.py:550-561`
- ✅ Oversized body → `413` before any `rfile.read` — `board/server.py:562-564`
- ✅ Bad JSON **and** bad UTF-8 → `400` — `board/server.py:565-568` (UTF-8 was previously an unhandled drop)
- ✅ Empty body kept as `{}` for `Content-Length: 0` — `board/server.py:566`; the missing-header `400` was explicitly requested, so no conflict
- ✅ `watcher_lock` non-blocking acquire *after* auth + rate limit, `409`, `finally` release — `board/server.py:917-942`
- ✅ Tests: 413 without read (`tests/test_board.py:944`), manual lock → 409 (`:1015`), lock held during run and free after (`:1046`), answer route still 200 (`:1035`); no real watcher process
- ✅ Scope: only `board/server.py` + `tests/test_board.py`; no docs/CSP/backup/watcher changes; `make check` green per report

### Strengths
- Two stray body readers (`/decide`, `move` fallback) folded into `_payload()` — otherwise the 1 MB cap was trivially bypassable.
- Invalid responses now replace two real connection-drops (bad UTF-8, non-object JSON → `AttributeError`).
- Verified against real clients: every UI `POST` to a `_payload()` route sends a body (`board/static/index.html:2484,2529,2670`), and the two `curl -X POST` watcher examples in `docs/agent-setup.md:144,275` send no body to a route that never parses one.

### Issues
**Critical** — none.

**Important** — none. (`HTTP/1.0` default means each response closes the connection, so the undrained oversized body cannot desync the next request. The UI's `api()` throws on non-2xx with `data.error`, so the new `409` surfaces cleanly.)

**Minor**
- `board/server.py:917-942`: `409` is now overloaded — "already active" vs "watcher exited non-zero" (`:934`). Programmatically indistinguishable in the API. Consider `423`/`429`.
- `board/server.py:550-564`: if `protocol_version` is ever raised to HTTP/1.1, these early returns must also set `self.close_connection = True`. Worth a one-line comment.
- `tests/test_board.py:1046-1063`: `board.subprocess.run = fake_run` patches the process-global `subprocess` module for the whole suite; a stand-in object would be tighter.
- `tests/test_board.py:1039`: `os.environ["T3_ARGS_FILE"]` is set without restore.
- No test covers lock release on the `OSError`/`TimeoutExpired` path (the report only asserts it by reading the `finally`).
- `board/server.py:1144` (decide): body is parsed before the id, so a bad id with a missing header reports the body error rather than `"invalid body or id"`.
- `/api/attachments` still does bare `int(Content-Length)` — pre-existing, out of brief.

### Assessment
**Approved.** Every acceptance item is implemented and tested at the line level; the extras (stricter non-object rejection, shared `_payload()`) close real holes without touching auth order, headers, or the 20 MB upload cap. Minors are polish, not correctness. `docs/api.md` drift is correctly deferred — flag it for the docs task.


## Links

- Back to [[t3-workflow Index]]
