---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3Abe656237-2654-4482-9853-ca16448b3e2d"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-03T14:25:25.884Z"
provider: "pi"
created: "2026-12-03T14:21:20.305Z"
updated: "2026-12-10T14:26:07.497Z"
source: "t3"
generated: true
---

# Review remediation Task 3

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-03 14:21 · user

Act as the review sub-agent for this task.

Review remediation Task 3 (test hygiene/browser artifact), read-only and task-scoped.

Brief:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-3-brief.md

Report:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-3-report.md

Diff:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/review-bf06710..a2fefd9.diff
Base bf06710; head a2fefd9.

Global constraints: Python stdlib only; browser script optional and not in CI/make; tests hermetic; no source/CSP/backup/CI changes; `make check` green; no Node dependency added.

Do not re-run suite; report has evidence. Read-only; no subagents.
Return: Spec Compliance (✅/❌/⚠️ file:line), Strengths, Issues (Critical/Important/Minor), Assessment. Under 400 words.

### 2026-12-03 14:21 · assistant

I'll start by reading the brief, report, and diff.

### 2026-12-03 14:25 · assistant

## Review — Task 3 (test hygiene + browser-smoke artifact)

### Spec Compliance

| # | Requirement | Status |
|---|---|---|
| 1 | `T3_BACKUPS_DIR` restored, no leak | ✅ `tests/test_board.py:49-53`, `:204-219` (`keep_env` + `addCleanup`, covers reports/backups/attachments) |
| 2 | Brittle count assertion replaced | ✅ `tests/test_board.py:508-534` (selectors + dialog containment + modifier check) |
| 3 | `git ls-files --error-unmatch` tracked check, skip only without git | ✅ `tests/test_docs.py:24-39`, `:110-120` |
| 4 | `smoke.js`: env base URL, board/report/brain, 390/768/1440, fail on console/CSP | ✅ `tests/browser/smoke.js:17-18`, `:140-160`, `:190-208` |
| 5 | `docs/browser-smoke.md` exact command + prerequisites | ✅ `docs/browser-smoke.md:22-56` |
| 6 | Not in CI/Makefile; no Node dependency | ✅ verified: no `tests/browser` in `Makefile`/`.github/workflows/check.yml`; no `package.json` tracked |
| 7 | stdlib-only, no source/CSP/CI changes | ✅ diff touches only `README.md`, two tests, two new files; `node --check` OK; all new doc links resolve |

### Strengths
- `keep_env` records ambient state *before* overriding and restores via closure — correct for both unset and set cases; the misplaced docstring is now real.
- New board test asserts invariants (class has a selector, `board-note` only as modifier, every `dialog-note` inside a `<dialog>`) rather than counts.
- Negative guard (`Makefile`/CI must not mention `tests/browser`) enforces "optional" mechanically, not in prose.
- I cross-checked every selector the script waits on against `board/static/index.html`/`brain.js` (e.g. `index.html:548,1047,1337`, `brain.js:259,533`) and confirmed `#report-<id>` deep-links open on initial load (`index.html:2731-2732`). Ticket ordering (`store.py:786-792`) does make `reverse()` newest-first, as documented.

### Issues
**Important**
1. `README.md:330-333` overstates: "report, backup and attachment directories … restored when the test ends". Only `test_board` and `test_backup` restore; `tests/test_flow.py:42`, `test_limits.py:36`, `test_release.py:38`, `test_tickets.py:39`, `test_verify.py:92` still set `T3_REPORTS_DIR` without cleanup. Narrow the sentence or widen the restore.
2. `smoke.js:85-92` navigates the report surface to `/#report-…` before the overflow check (`:155-160`), so the standalone report page's horizontal overflow is never measured, though `docs/browser-smoke.md` claims it per surface.

**Minor**
3. `tests/test_docs.py:110-117` gates `is_file()` and README-link assertions behind `git_available()`, losing checks in non-git trees; `:132-134` skips tracked assertions silently instead of with a stated reason.
4. `smoke.js:213` "OK: N checks passed" excludes SKIPs; a missing Chromium build exits `1` (`:167`), not the documented `2`.
5. `tests/test_board.py:517-522` still hardcodes attribute order (`class="hint board-note"`, `<p class="dialog-note">`) — less brittle, not order-independent.

### Assessment
**Approve.** No critical defects; the two Important items are one-sentence/one-assertion fixes. Suite evidence taken from the report; I did not re-run `make check`.


## Links

- Back to [[t3-workflow Index]]
