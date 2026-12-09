---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A6f4bd00b-3148-43d1-abc9-ed72bf5b56cc%3Adelegate-task%3A03a798fa-e4bc-405f-8433-f36f164f7c5a"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-02T00:56:18.220Z"
provider: "pi"
created: "2026-12-02T00:44:58.032Z"
updated: "2026-12-09T00:56:31.410Z"
source: "t3"
generated: true
---

# Implement Task 6: strict style CSP

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-02 00:44 · user

Act as the implementation sub-agent for this task.

You are implementing Task 6: Strict style CSP (remove the style unsafe-inline exception).

Read your task brief first — exact requirements:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-6-brief.md

Context: t3-workflow on branch hardening/production-readiness, Python 3.12 stdlib only. Tasks 1–5 are done, including the metrics routes. Work from:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening

Important: `board/static/index.html` has four `style=` occurrences (three static attributes and one approval-count chip built in JS). Convert all four to CSS classes so CSP can drop style `unsafe-inline`. Add the response nonce to the `<style>` tag in `_page`, keep it on every `<script>`, and set `style-src 'self' 'nonce-…'`. Do not add a dependency, CDN, or build step. Do not change visual semantics, layout, or colors.

Global constraints: tests hermetic; existing page markers/ids and all security headers preserved; no source changes outside the three named files; `make check` green; conventional commit. Do not spawn subagents.

TDD: extend `tests/test_board` CSP/marker tests first. Run `python3 -m unittest tests.test_board -v` and `make check`. A manual browser smoke is desirable but do not install Node/Playwright; if the existing environment makes it easy, run it, otherwise report that the controller will do the final browser smoke.

Report file:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-6-report.md

Report back ONLY: status, commits, one-line test summary, concerns, report path.

### 2026-12-02 00:45 · assistant

I'll start by reading the task brief.

### 2026-12-02 00:46 · assistant

Now the TDD tests first (red):

### 2026-12-02 00:47 · assistant

Red confirmed (3 failures). Now the implementation:

### 2026-12-02 00:47 · assistant

Now the HTML:

### 2026-12-02 00:50 · assistant

Board render at 1440 is correct (warn-colored Approvals chip, soft board note). Now dialogs + 390 width via a stdlib-only CDP client:

### 2026-12-02 00:55 · assistant

Browser smoke passed: 0 CSP violations, computed styles identical, no overflow at 1440/390. Cleaning up and running the full gate:

### 2026-12-02 00:55 · assistant

Now the report file:

### 2026-12-02 00:56 · assistant

**Status:** complete — Tasks 6 goal met (style `unsafe-inline` removed, four inline styles became classes, nonce on `<style>` and every `<script>`).

**Commits:** `809f0e5 feat(security): remove inline style exception from CSP` (6 files: `board/server.py`, `board/static/index.html`, `tests/test_board.py`, plus `docs/security.md`, `docs/production-readiness-research.md` §3.12, plan status line).

**Tests:** `tests.test_board` 99 OK; `make check` → 272 OK (2 skipped) + bridge 27 OK; headless-Chrome smoke at 1440/390 (board, report dialog, attachment preview, project/adopt dialogs) → 0 CSP violations, computed styles identical to the former inline declarations, no overflow.

**Concerns:**
1. `guide.html` also has a `<style>` block and is served via `_send_static`, so `server.py` now injects the nonce there too (HTML only) — without it the guide page's styling would break; `guide.html` itself is unmodified (no fourth file touched).
2. `_with_nonce` is a textual `<script`/`<style` replace (same pattern the old code used for scripts); the new page test guards the style half against future regressions.
3. Three docs were updated because they asserted the now-false exception; `docs/security-hardening-plan.md` was left as the historical record.
4. Browser tooling was throwaway `/tmp` stdlib CDP scripts — no Node/Playwright added; a 768 px pass and fresh-clone `make check` remain on the controller's release gate.
5. Not pushed.

**Report:** `/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-6-report.md`


## Links

- Back to [[t3-workflow Index]]
