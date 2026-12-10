---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3A14478209-4177-44b8-91b6-99bfedf02e07"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-03T14:21:01.779Z"
provider: "pi"
created: "2026-12-03T14:07:26.136Z"
updated: "2026-12-10T14:21:07.418Z"
source: "t3"
generated: true
---

# Remediation Task 3: tests/browser artifact

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-03 14:07 · user

Act as the implementation sub-agent for this task.

You are implementing remediation Task 3: Test hygiene and a real browser-smoke artifact.

Read your task brief first — exact requirements:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-3-brief.md

Context: t3-workflow branch hardening/production-readiness, Python 3.12 stdlib only. This closes code-review test-hygiene and auditability findings. Work from:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening

Global constraints: stdlib-only Python runtime; the browser script is optional tooling and must not be added to CI or required by `make check`; tests hermetic; no source/CSP/backup/CI changes; `make check` green; conventional commit; no history/force-push. No subagents.

For the browser artifact: accept a base URL from an environment variable, use Playwright if available, cover board/report/Second Brain graph+note at 390/768/1440, assert no CSP/console errors and no horizontal overflow. Put the exact command/prerequisites in `docs/browser-smoke.md`. Do not install or vendor Node dependencies.

Report file:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-3-report.md

Report back ONLY: status, commits, one-line test summary, concerns, report path.

### 2026-12-03 14:07 · assistant

I'll start by reading the task brief.

### 2026-12-03 14:12 · assistant

Now I'll write the browser smoke script.

### 2026-12-03 14:13 · assistant

Now the test hygiene fixes in `tests/test_board.py`:

### 2026-12-03 14:20 · assistant

**Status:** COMPLETE

**Commits:** `a2fefd9 test: make board tests hermetic and add browser smoke artifact` (base `bf06710`, branch `hardening/production-readiness`, not pushed)

**Test summary:** `make check` exit 0 — 284 tests OK (2 pre-existing integration skips) + bridge 27 OK; `node --check` on the new script OK, its missing-base-URL/missing-Playwright paths exit 2, and both its happy/failure control flow verified with a throwaway stub outside the repo.

**Changes:**
- `tests/test_board.py`: `keep_env()` restores `T3_REPORTS_DIR`/`T3_BACKUPS_DIR`/`T3_ATTACHMENTS_DIR` per test (verified: unset stays unset, ambient value restored); stray no-op docstring fixed; count-of-`class="dialog-note"` replaced with source/behaviour assertions (every `board-note` also carries `hint`, every `dialog-note` sits inside a `<dialog>`) — mutation-checked both directions.
- `tests/test_docs.py`: research/plan docs proven tracked via `git ls-files --error-unmatch`, skipping only when git cannot read the checkout; new guard that `tests/browser/smoke.js` + `docs/browser-smoke.md` exist, are tracked, and appear in neither `Makefile` nor the CI workflow.
- `tests/browser/smoke.js` (new, optional): `T3_BASE_URL`-driven Playwright run over board, report page + report dialog, and Second Brain note dialog + graph canvas at 390/768/1440, failing on console errors, page errors, CSP violations and horizontal overflow; exits 2 with install instructions when Playwright/base URL are missing. No deps added.
- `docs/browser-smoke.md` (new) + `README.md`: exact install/run commands, prerequisites, options, assertions, exit codes, non-CI rationale.

**Concerns:** the script was not run against a real browser (installing Playwright is out of scope), so first-run timing waits are unproven; report surface SKIPs (exit 0) when no `done` ticket has a saved report.

**Report:** `.superpowers/sdd/code-review-remediation-plan/task-3-report.md`


## Links

- Back to [[t3-workflow Index]]
