---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3Aca10dcd0-b97d-4b6a-a5f5-7af0600afdb2"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-03T14:04:32.568Z"
provider: "pi"
created: "2026-12-03T13:56:25.891Z"
updated: "2026-12-10T14:05:07.180Z"
source: "t3"
generated: true
---

# Remediation Task 2: backup refactor

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-03 13:56 · user

Act as the implementation sub-agent for this task.

You are implementing remediation Task 2: Make backup families data-driven and errors clean.

Read your task brief first — exact requirements:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-2-brief.md

Context: t3-workflow branch hardening/production-readiness, Python 3.12 stdlib only. This addresses a code-review Standards smell (shotgun surgery) and Spec error-handling/offsite findings. Work from:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening

Global constraints: stdlib only; no dependencies; preserve backup names/retention/current semantics; tests hermetic; `make check` green; conventional commit; no history/force-push. Do not touch board/server, CSP, CI, or watcher. No subagents.

Rulings already made: offsite snapshots are intentionally pruned with the same `keep` policy; the current snapshot and unrelated files are protected. Document/test that. Expected CLI errors should be concise, no traceback.

Report file:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-2-report.md

Report back ONLY: status, commits, one-line test summary, concerns, report path.

### 2026-12-03 13:56 · assistant

I'll start by reading the task brief.

### 2026-12-03 13:59 · assistant

Now implementing the refactor in `tickets/backup.py`.

### 2026-12-03 14:04 · assistant

**Status:** COMPLETE

**Commits:** `bf06710 refactor(backup): make snapshot families data-driven and errors clean` (4 files: `tickets/backup.py`, `tickets/cli.py`, `tests/test_backup.py`, `docs/operations.md`; working tree clean, no push, no history rewrite)

**Tests:** `python3 -m unittest tests.test_backup` → 18 tests OK; `make check` → 283 tests OK (skipped=2) + bridge 27 OK.

**Concerns:**
1. `backup_snapshot` keeps its public keyword signature, so a new family is one table row *plus* its source arg; a row without a source raises a clean `RuntimeError` (guard untested).
2. Backup errors catch the expected set (`OSError`, `RuntimeError`, `ValueError`, `sqlite3.Error`), not bare `Exception`; genuine bugs keep their traceback. A literal "never traceback" reading would need `Exception` added.
3. `board/server.py` still globs `tickets-*.sqlite` for backup age — task-5 item, out of scope.
4. The new `docs/operations.md` offsite/error sentences have no `tests/test_docs.py` guard (file not in this task's list).

**Report:** `/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-2-report.md`


## Links

- Back to [[t3-workflow Index]]
