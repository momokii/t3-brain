---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A12072e6a-584b-4db8-b2c8-7ebda381edcc%3Adelegate-task%3A207b8fed-fec0-414a-8852-0a247e010a98"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-01T15:47:49.996Z"
provider: "pi"
created: "2026-12-01T15:45:59.531Z"
updated: "2026-12-08T15:48:18.524Z"
source: "t3"
generated: true
---

# Review Task 2: durable backups

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-01 15:45 · user

Act as the review sub-agent for this task.

You are reviewing one task's implementation: first whether it matches its requirements, then whether it is well-built. This is a task-scoped gate; a broad whole-branch review happens later.

## What Was Requested
Read the task brief:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-2-brief.md

Global constraints:
- Python 3.12, standard library only; no new runtime dependencies.
- Tests hermetic with temp directories; no live state changes.
- Existing backup paths/state conventions remain compatible; no destructive data migration.
- `make check` green before commit; conventional commit.
- Do not touch board/server, watcher, or CSP.

## What the Implementer Claims They Built
Read:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-2-report.md

## Diff Under Review
Base: 55daee22411f3fa84c9f224b05b71c7e45bd1729
Head: 2965516408c8573011de7d898a640609ab674379
Diff file:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/review-55daee2..2965516.diff

Read the diff file once. Do not re-run the suite; the report carries test evidence. Inspect outside the diff only for a concrete named risk. Read-only: do not mutate the working tree, index, HEAD, or branch.

Do not spawn subagents.

Return:
### Spec Compliance (✅/❌/⚠️ with file:line)
### Strengths
### Issues (Critical / Important / Minor, each with file:line)
### Assessment (Task quality: Approved | Needs fixes; reasoning)

Under 400 words.

### 2026-12-01 15:46 · assistant

I'll start by reading the task brief, report, and diff.

### 2026-12-01 15:46 · assistant

Now let me check the concrete named risks outside the diff (audit path claim, attachments env var, store backup naming).

### 2026-12-01 15:47 · assistant

### Spec Compliance
- ✅ Seam matches exactly: `tickets/backup.py:86-160` (`backup_snapshot(store, out_dir, *, reports_dir, attachments_dir, audit_path, keep=7, offsite=None)`), one function, stdlib only.
- ✅ Flat stamp-matched names: `tickets/backup.py:109-146`; stamp derived from `store.backup`'s own `tickets-<stamp>.sqlite` (verified `store.py:802-813` emits `%Y%m%d-%H%M%S`). Reports dir now uses the full stamp (justified deviation).
- ✅ Only existing paths copied: `tickets/backup.py:127-141` (`is_dir`/`is_file` guards, missing family skipped).
- ✅ Independent per-family pruning, just-written and unrelated files protected: `tickets/backup.py:30-35, 67-83`; `keep<=0` disables; `notes-*`/`keep-me.json` untouched (test `tests/test_backup.py:203-237`).
- ✅ Offsite is a copy, failure hard: `tickets/backup.py:150-160`; same-dir rejected *before* any write (`:103`); CLI test proves non-zero (`tests/test_backup.py:287-305`).
- ✅ CLI defaults `T3_REPORTS_DIR`/`T3_ATTACHMENTS_DIR`/`T3_AUDIT_PATH` (`tickets/cli.py:140-142`). Verified against reality outside the diff: `board/server.py:398` default attachments dir and the bridge's `AUDIT_PATH = ~/.local/state/t3-bridge/audit.jsonl` (`bridge/t3_bridge.py:54-57`) — the audit-path correction in docs is accurate, not invented. `deploy/t3-backup.service.in` still works unmodified.
- ✅ All four brief tests present (`tests/test_backup.py:117-200, 203-237`), restore round-trip reads the ticket's attachment path from the restored DB.
- ✅ Docs: `docs/operations.md:93-111` (snapshot table, offsite), `:127-169` (restore stops writers first, all four families), `:219-245` (drill); README data table + audit row + backup paragraph.
- ✅ No board/server, watcher, or CSP change. Conventional commit. Tests hermetic (temp dirs, env restored, subprocesses bounded by `timeout=30`).

### Strengths
- Protect-by-resolved-path pruning correctly survives a clock-skewed future-dated file — a real failure mode the test pins.
- Offsite path is rejected before `mkdir`/write, so a misconfigured run cannot destroy the snapshot it is about to take (`tickets/backup.py:103`, asserted by `tests/test_backup.py:239-242`).
- Correctly found and documented the pre-existing inaccurate audit path instead of propagating it.
- Report honestly separates unit-proven attachment round-trip from the real-data drill; concerns section is candid (docker mount gap, legacy snapshots).

### Issues
**Important**
- `tickets/backup.py:40-46` — an env var set to the empty string (`T3_REPORTS_DIR=`) yields `Path("")` → `Path(".")`, so the *current working directory* is silently copied as `reports-<stamp>/` (and can recurse if `--out` is inside it). Same shape as the pre-existing `board/server.py:292` pattern, so consistent with conventions, but for a backup tool that silently duplicates the wrong tree. Guard with `... or default`.

**Minor**
- `tests/test_backup.py:305` — asserts `"Traceback"` in stderr, enshrining an uncaught traceback as the expected contract; a clean message + exit 1 would be nicer. The brief only requires a hard error, so not a blocker.
- `tickets/backup.py:30-35` — `reports-*`/`attachments-*` globs are prefix-loose: an unrelated directory named `reports-archive/` inside the backup dir is pruned. Documented contract says "dedicated directory", so acceptable.
- `docs/operations.md:133-139` — the restore block still hard-`cp`s `attachments-*`/`audit-*`; for a legacy snapshot it emits errors, with the skip instruction only in prose below.

### Assessment
**Approved.** Every brief bullet is implemented at the named seam, the four required tests exist and each maps to an acceptance criterion, and the doc-facing facts I spot-checked outside the diff (attachments dir, bridge audit path, backup unit, `edit --attachment`) are all correct. The empty-env-var hazard is a one-line hardening nit, not a reason to block.


## Links

- Back to [[t3-workflow Index]]
