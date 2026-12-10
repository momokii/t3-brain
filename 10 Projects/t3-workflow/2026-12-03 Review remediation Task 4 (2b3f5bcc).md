---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3A2b3f5bcc-6ab3-458e-bcbd-d88e4593aa11"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-03T14:48:09.332Z"
provider: "pi"
created: "2026-12-03T14:45:19.838Z"
updated: "2026-12-10T14:49:07.860Z"
source: "t3"
generated: true
---

# Review remediation Task 4

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-03 14:45 · user

Act as the review sub-agent for this task.

Review remediation Task 4 (CI pinning + audit rotation + resource docs), read-only and task-scoped.

Brief:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-4-brief.md

Report:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-4-report.md

Diff:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/review-7306490..9783d1c.diff
Base 7306490; head 9783d1c.

Global constraints: stdlib only; no timer/CI audit hook; tests hermetic; no board/CSP/backup/watcher changes; `make check` green. Actions pinned SHAs; optional resource limits documented as not implemented.

Do not re-run suite; report has evidence. Read-only; no subagents.
Return: Spec Compliance (✅/❌/⚠️ file:line), Strengths, Issues (Critical/Important/Minor), Assessment. Under 400 words.

### 2026-12-03 14:45 · assistant

I'll review the brief, report, and diff.

### 2026-12-03 14:48 · assistant

## Spec Compliance

- ✅ **Actions pinned to 40-hex SHAs with version comments** — `.github/workflows/check.yml:22-23`. Independently verified: `git ls-remote` shows `refs/tags/v4.4.0 → 11d5960a…` and `refs/tags/v5.6.0 → a26af69b…`. Pins are real, not guessed.
- ✅ **Workflow guards kept** — `permissions: contents: read`, `timeout-minutes: 15`, `run: make check` untouched (same file).
- ✅ **Rotation script contract** — stdlib only; `--path/--max-bytes/--keep/--dry-run` (`scripts/rotate_audit.py:190-202`), 10 MiB + keep 7 defaults (`:32-34`), single `os.replace` (`:156`), prune only after rotate+create (`:144-159`), stamped-name-only prune filter (`:44`), non-zero + one-line errors (`:204-207`).
- ✅ **"Never delete unrotated data"** — below threshold returns before pruning (`:139-147`); post-rename failure prunes nothing (tested).
- ✅ **Hermetic tests** — 15 tests, `mkdtemp`, injected `moment`, no network/real state (`tests/test_rotate_audit.py`).
- ✅ **Docs: command + bridge appends + no timer** — `docs/operations.md:203-236,286`; no Makefile/CI/deploy reference, asserted in `tests/test_docs.py:115`.
- ✅ **test_cmd host-wide risk + optional limits, no code change** — `docs/security.md:65-97` (1800 s matches `watcher.py:51`).
- ✅ **Constraints** — 6 files, no board/CSP/backup/watcher edit; no timer or CI hook; `make check` evidence present (not re-run).
- ⚠️ **CHANGELOG** — no `### Added` bullet; prior hardening commits (`c80af21`, `0b80916`) *did* add Unreleased entries, so the convention exists (`CHANGELOG.md:9`). Report concern 8.
- ⚠️ `tests/test_docs.py` is outside the brief's file list, but the brief names that suite and the guards protect this task's contract — acceptable.

## Strengths

Failure ordering (rename → create → prune) with a test proving no seeded archive is pruned when `create_live` fails; dry-run proven to predict the real run exactly; stranger files (`*.bak`, `*.d`, other logs) immune; `--keep 0` mirrors `backup --keep 0`; SHAs verified upstream rather than asserted; real drill run on a copy, live log only read.

## Issues

**Important**
- `scripts/rotate_audit.py:107-110` recreates the live file as `0600` owned by the invoker. The bridge's file was `0664`; run under sudo/another user, later `audit()` appends (`bridge/t3_bridge.py:91-94`) hit EACCES, and group readers silently lose access. `docs/operations.md:219` states "mode 600" but never "run as the `t3-watcher` user".

**Minor**
- `:144` `survivors = existing + [archive]` assumes the new archive sorts last; a backwards clock could make the just-rotated archive a prune candidate. `sorted(...)` fixes it; untested.
- `:75-78` `archives()` swallows `OSError` → silent under-report (`keep: 1`) instead of an error.
- No directory fsync after `:156-157`; "atomic" holds for readers, not for power loss.
- Below threshold no `keep:` line, so a lowered `--keep` looks applied.
- Docstring `:18-19` "only names this script itself creates" overstates: pre-existing stamp-shaped files are prunable.

## Assessment

Approve with comments — no evidence-loss path in the documented flow. Request: the mode/ownership sentence, the `sorted()` guard, and the CHANGELOG bullet.

Skills used: `code-review`, `documentation-and-adrs`.


## Links

- Back to [[t3-workflow Index]]
