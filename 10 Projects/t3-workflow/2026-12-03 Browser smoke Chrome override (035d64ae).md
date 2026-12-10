---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3A035d64ae-344b-49c3-9101-ef8aef8f8e61"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-03T15:11:42.564Z"
provider: "pi"
created: "2026-12-03T15:06:07.667Z"
updated: "2026-12-10T15:12:08.233Z"
source: "t3"
generated: true
---

# Browser smoke Chrome override

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-03 15:06 · user

Act as the implementation sub-agent for this task.

The new optional browser smoke cannot run in this environment because Playwright's expected headless-shell build is absent, while a Chrome for Testing binary is available. Add a supported override without installing dependencies.

Work from: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening

Change:
- `tests/browser/smoke.js`: add optional `T3_CHROME` (absolute path to a Chrome/Chromium executable) and pass it as `executablePath` to `chromium.launch`. Keep the default behavior when unset. Keep the prerequisite error/exit code for a missing Playwright or browser.
- `docs/browser-smoke.md`: document `T3_CHROME` with an example; explain it is for environments with a system Chrome but no Playwright browser install. Do not add Node deps or CI hooks.
- Add/update as needed in `tests/test_docs.py` to assert the docs mention `T3_CHROME` and the script reads it; do not require Node.
- Run `node --check tests/browser/smoke.js`, focused docs test, `make check`.
- Commit `test: allow an explicit Chrome path in browser smoke`. No source/CSP/backup changes. No subagents.
- Append a report to: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/browser-artifact-fix-report.md
Report: status, commit, test summary, report path.

### 2026-12-03 15:06 · assistant

I'll start by exploring the target worktree and the relevant files.

### 2026-12-03 15:11 · assistant

**Status:** COMPLETE — committed `9496d88 test: allow an explicit Chrome path in browser smoke` (only `tests/browser/smoke.js`, `docs/browser-smoke.md`, `tests/test_docs.py`; working tree clean).

**Change**
- `smoke.js`: `CHROME = (process.env.T3_CHROME || '').trim()`; `launchOptions()` returns `{headless}` and adds `executablePath` only when set; `chromium.launch(launchOptions())`. One-line banner naming the browser; launch-failure hint now also offers `T3_CHROME=… node tests/browser/smoke.js`; exit `2` for missing Playwright/browser unchanged.
- `docs/browser-smoke.md`: prerequisite 3 note, Options row, new “Using a Chrome you already have” section with a full example, the absolute-path/bad-path-exits-2 facts, and “no Node dependency”.
- `tests/test_docs.py`: existing smoke test now asserts the guide mentions `T3_CHROME` + `executablePath` and the script reads `process.env.T3_CHROME` and passes `executablePath`; all prior guards (no `tests/browser` in `Makefile`/CI) kept; no Node.

**Tests**
- `node --check tests/browser/smoke.js` → OK
- `python3 -m unittest tests.test_docs` → 19 tests, OK
- `make check` → `Ran 309 tests … OK (skipped=2)` + bridge `Ran 27 tests … OK`
- Behaviour proof: with `T3_CHROME=/home/kelanach/.cache/puppeteer/chrome/linux-157.0.8103.78/chrome-linux64/chrome` the browser launched (previously exit `2` at `chromium.launch`); unset still exits `2` with the prerequisite hints.

**Report:** `/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/browser-artifact-fix-report.md`


## Links

- Back to [[t3-workflow Index]]
