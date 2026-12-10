---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3A1a4daaf6-0a53-4641-b554-113328709ca8"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-03T13:55:07.956Z"
provider: "pi"
created: "2026-12-03T13:51:52.243Z"
updated: "2026-12-10T13:56:07.040Z"
source: "t3"
generated: true
---

# Finish tokenless POST docs

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-03 13:51 · user

Act as the implementation sub-agent for this task.

Follow-up docs fix from the Task 1 re-review. Work in:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening

Two docs still repeat the false claim that every POST needs the token:
- README.md:303 says “Every `POST` needs `X-Board-Token`”
- docs/ui-ticket-states.md:577 repeats it

The code has two tokenless read-only POST aliases: `POST /healthz` and `POST /api/catalog` (`board/server.py:1188,1198`), now documented in docs/api.md/AGENTS.md. Reword both to “every mutating POST” (or equivalent) and name the read-only exceptions where appropriate.

Also add a docs test assertion (in tests/test_docs.py) that README no longer claims every POST needs the token. Do not touch source/CSP/backup/CI. Run `python3 -m unittest tests.test_docs -v` and `make check`; commit `docs: finish tokenless POST wording`; append a fix report to the Task 1 report file.
Report back: status, commit, one-line test summary, report path.

### 2026-12-03 13:52 · assistant

I'll start by examining the target files and current state.

### 2026-12-03 13:52 · assistant

Now the docs test assertion:

### 2026-12-03 13:54 · assistant

Now the fix report append:

### 2026-12-03 13:55 · assistant

**Status:** COMPLETE

**Commit:** `9e84d24` — `docs: finish tokenless POST wording`
- `README.md:303` → "Every **mutating** `POST` needs `X-Board-Token`" + names the read-only tokenless aliases `POST /healthz` and `POST /api/catalog`
- `docs/ui-ticket-states.md:577` → same wording ("every mutating `POST`, bar the read-only … aliases")
- `tests/test_docs.py` → new `test_the_readme_does_not_claim_every_post_needs_the_token` (asserts mutating wording present, bare "Every `POST` needs `X-Board-Token`" absent, aliases named, and pins the same wording in the UI doc)

**Tests:** `tests.test_docs` 16/16 OK; `make check` → 280 tests OK (skipped=2, T3 integration gate) + bridge suite 27 OK.

**Report:** `/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-1-report.md` (appended "Fix report — re-review follow-up"; that directory is gitignored, so it stays a local artifact — no second commit).

Note: `docs/api.md:52` ("Every `POST` that takes a JSON object requires a token") left untouched — already body-qualified and accepted in the prior pass. No source/CSP/backup/CI changes.


## Links

- Back to [[t3-workflow Index]]
