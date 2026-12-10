---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3Ae8b63021-adec-43e9-8ac4-2de2f15a92cd"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-03T14:07:09.405Z"
provider: "pi"
created: "2026-12-03T14:05:13.271Z"
updated: "2026-12-10T14:08:07.230Z"
source: "t3"
generated: true
---

# Review remediation Task 2

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-03 14:05 · user

Act as the review sub-agent for this task.

Review remediation Task 2 (backup family refactor/error handling), read-only and task-scoped.

Brief:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-2-brief.md

Report:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-2-report.md

Diff:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/review-9e84d24..bf06710.diff
Base 9e84d24; head bf06710.

Global constraints: stdlib only; preserve backup semantics/retention/names; tests hermetic; no board/CSP/CI/watcher changes; `make check` green. Rulings: offsite shares retention intentionally; expected errors clean, unexpected bugs may traceback.

Do not re-run suite; report has evidence. Read-only; no subagents.
Return: Spec Compliance (✅/❌/⚠️ file:line), Strengths, Issues (Critical/Important/Minor), Assessment. Under 400 words.

### 2026-12-03 14:05 · assistant

I'll start by reading the brief, report, and diff.

### 2026-12-03 14:07 · assistant

## Spec Compliance

| Item | Verdict |
|---|---|
| One `(key, glob, is_directory)` table driving keys, protect set, prune, offsite copy | ✅ `tickets/backup.py:34-46`, `:91`, `:139-146`, `:148`, `:156` |
| Names/retention preserved (`replace("*", stamp)` ≡ old f-strings; literals still pinned) | ✅ `backup.py:126-128`, `:146`; literals at `tests/test_backup.py:124-131` unchanged |
| "Adding a family is one row" | ⚠️ `backup.py:131-138` — still needs a source kwarg + CLI flag; guard untested |
| CLI clean `backup failed: …`, exit 1, no traceback | ✅ `tickets/cli.py:118-134`, `:227-235`; `finally: store.close()` at `:270` still runs on the early `return 1` |
| Offsite retention explicit (test + docs) | ✅ `tests/test_backup.py:250-281`; `docs/operations.md:118-126` |
| Raw `Traceback` assertion removed | ✅ `tests/test_backup.py:412-424` |
| Scope: 4 files, no board/CSP/CI/watcher; conventional commit | ✅ `bf06710`, `git status` clean |
| `make check` green | ✅ per report evidence (not re-run, per instruction); 15→18 tests consistent with 1 rename + 3 additions |

## Strengths

- Names are preserved *by construction*: the snapshot name and the prune glob are the same string, so a family can no longer be written under one name and pruned under another.
- `DB_PREFIX/DB_SUFFIX` derived from the db row (`backup.py:46`) removes the duplicate `"tickets-"`/`".sqlite"` literals that previously had to match `store.py:807`.
- Error handling names the classes it expects (`cli.py:231`) and leaves bugs tracebacking — matches the ruling, and the report discloses the choice rather than over-claiming.
- Offsite test asserts both directions (old offsite family gone, just-written + strangers + local snapshot intact, exact `pruned` set) — strong, not a smoke test.
- Report is candid about the three residual gaps instead of hiding them.

## Issues

**Critical** — none.

**Important** — none.

**Minor**
1. `backup.py:46` — `next(...)` has no default, so deleting/renaming the `db` row raises a bare `StopIteration` at import, unlike the deliberate `RuntimeError` at `:137-138`.
2. `backup.py:137-138` — the missing-source guard fires *after* `store.backup(out_dir)` at `:123`, leaving a stray `tickets-*.sqlite` while reporting failure; dev-only path, untested.
3. `backup.py:42` — `FAMILY_KEYS` silently changed meaning (was the 3 non-db keys, now includes `db`). No in-repo consumer, but the name now overlaps `SOURCE_KEYS`; the old tuple was unambiguous.
4. `tests/test_backup.py:244-248` derives expectations from `FAMILIES` itself, so it proves derivation, not correctness — adequate only because `:124-131` still asserts literal names.
5. `store.py:807` still hardcodes the db filename, so the table governs validation/prune but not production; correctly deferred to the Task 5 stamp item.

## Assessment

**Approve.** Behaviour-preserving refactor with the two highest-risk semantics (name/glob coupling, protect sets) pinned by tests, and CLI failures now readable for `OnFailure=t3-alert@%N.service`. The five minors are polish, not blockers.


## Links

- Back to [[t3-workflow Index]]
