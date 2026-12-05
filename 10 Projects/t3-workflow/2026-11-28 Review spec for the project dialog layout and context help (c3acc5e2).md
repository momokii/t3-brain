---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A0a3875f3-b7d8-4b2a-a2ab-20acd7db9556%3Adelegate-task%3Ac3acc5e2-70e2-4518-9bed-d246a2545146"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T07:37:02.002Z"
provider: "pi"
created: "2026-11-28T07:34:44.195Z"
updated: "2026-12-05T07:37:18.334Z"
source: "t3"
generated: true
---

# Review: spec for the project dialog layout and context help

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 07:34 · user

Act as the review sub-agent for this task.

Spec review of /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: d4eabb5. Diff: `git diff d4eabb5...HEAD`. Commits: `git log d4eabb5..HEAD --oneline` (42754d0, b7252d1).

Read-only. Do not edit, commit or push. Report in chat only.

Spec, verbatim from the owner:
1. "pastikan juga untuk semua hal jika butuh penjelasan atau konteks dapat dibantu penjelasannya ya"
2. "kemudian seperti di atas, untuk add project kenapa ini jadi broken" — with a screenshot showing the Register-project dialog: the existing-projects list stretched the dialog past the viewport, long absolute paths caused horizontal overflow, and Cancel/Register were below the fold.

Relevant files: board/static/index.html (dialog CSS, project list, sticky action row, titles, `/#projects`), tests/test_board.py. You can run a headless screenshot if useful: `/home/kelanach/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --window-size=1000,900 --virtual-time-budget=6000 --screenshot=/tmp/rev-projects.png 'http://100.124.184.116:8787/#projects'` (read-only against the live board).

Brief: (a) missing/partial requirements; (b) behaviour in the diff that was not asked for; (c) implemented-looking-wrong. Specifically check: does the dialog now fit and scroll with Cancel/Register reachable at 900px and at 600px height? Are "all things that need explanation" meaningfully helped, or only a couple of titles? Quote the spec line for each finding. Under 400 words. One-line count + worst finding.

### 2026-11-28 07:34 · assistant

I'll start by examining the repo state and the diff.

### 2026-11-28 07:36 · assistant

**Spec review — d4eabb5...HEAD (42754d0, b7252d1)**

Verified: the dialog fix works. Live board `/#projects` screenshotted at 1000×900, 1000×600, 1000×500, 390×700: dialog capped at 88vh, `Cancel`/`Register` always on-screen, long paths ellipsised (`…/code/perso…`), list capped with its own scroll. `make check` → 27 tests, OK.

**(a) Missing / partial**
1. Spec: *"pastikan juga untuk semua hal jika butuh penjelasan atau konteks dapat dibantu penjelasannya ya"* — "all things". The diff adds three hover `title`s (`Move`, `Force move…`, `Remove…`) plus one guide link. `guide.html` and `docs/` are untouched. Still zero explanation for the column semantics (`Backlog` vs `Ready` vs `In progress` vs `Blocked`), the `Done: 2` counter, or `p1…p5` — the things a newcomer actually has to guess. And `title` is hover-only: at the 390px layout the board supports there is no hover at all, so this helps nobody on a phone.
2. Fix is unverified by tests. `assertIn("row actions", raw)` / `assertIn("#projects", raw)` only match source substrings; nothing asserts `max-height`, `position: sticky` or that the actions stay reachable, so the original breakage can return green.

**(b) Not asked for**
3. `row actions` was also applied to `dlg-ticket` and `dlg-adopt` — broadened beyond the reported dialog, with no visual evidence in the diff.
4. `if (location.hash === '#projects') openProjectDialog();` — a new hash route (consistent with `#new`/`#adopt`, but undocumented).

**(c) Implemented-looking-wrong**
5. b7252d1 exists only to make a substring assertion pass: commit message says *"The layout test looks for the phrase; a line break inside it made the assertion miss."* The test now dictates line-breaking in user-facing prose — that class of test will break again on the next copy edit and invites editing the copy rather than the test.
6. User-facing copy narrates the fix: *"The list scrolls, and the buttons below stay reachable."* That is changelog text inside a dialog and becomes a lie the moment the layout changes.
7. `88vh` / `26vh` rather than `dvh`, and `overflow-x: hidden` hides overflow instead of preventing it: on mobile with a dynamic toolbar 88vh exceeds the visible viewport, so the actions can drop off screen again — precisely the reported symptom. Not reproducible in headless (no dynamic toolbar), so flagging as risk.

**Count: 7 findings (2 missing/partial, 2 unasked, 3 wrong-looking). Worst: finding 1 — "all things need explanation" is served by three hover-only tooltips, nothing for the status columns, and nothing that works on a touch viewport.**


## Links

- Back to [[t3-workflow Index]]
