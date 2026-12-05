---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A0a3875f3-b7d8-4b2a-a2ab-20acd7db9556%3Adelegate-task%3A4b3b4195-2879-4e28-b35e-9a1a984b7e6f"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T07:36:44.155Z"
provider: "pi"
created: "2026-11-28T07:34:44.143Z"
updated: "2026-12-05T07:37:18.320Z"
source: "t3"
generated: true
---

# Review: standards for the project dialog layout

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 07:34 · user

Act as the review sub-agent for this task.

Standards review of /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: d4eabb5. Diff: `git diff d4eabb5...HEAD` (three-dot). Commits: `git log d4eabb5..HEAD --oneline` (42754d0, b7252d1).

Read-only. Do not edit, commit or push. Report in chat only.

Documented standards: AGENTS.md (invariants 1-11, stdlib only, hermetic tests, docs in English, board token rules), docs/architecture.md, docs/api.md, docs/usage.md. The repo overrides the baseline.

Baseline smells (judgement calls only): Mysterious Name; Duplicated Code; Feature Envy; Data Clumps; Primitive Obsession; Repeated Switches; Shotgun Surgery; Divergent Change; Speculative Generality; Message Chains; Middle Man; Refused Bequest.

Brief: report per file/hunk (a) documented-standard violations, citing file + rule; (b) baseline smells, named and quoted. Hard vs judgement calls. Skip tooling-enforced things. Note anything about CSS/layout that a reviewer can verify from the diff (dialog sizing, sticky footer, focus/accessibility of the project list). Under 400 words. One-line count + worst finding in this axis.

### 2026-11-28 07:34 · assistant

I'll start by reading the diff and the documented standards.

### 2026-11-28 07:36 · assistant

**Standards review — d4eabb5...HEAD (42754d0, b7252d1). `make check` passes (27 tests).**

**Hard / repo-declared**

- **No CHANGELOG entry.** `CHANGELOG.md` header: *"All notable changes to this project are documented here"*, with an `[Unreleased]` section; `d4eabb5` (the fixed point) added entries. Two user-visible board changes, none recorded. — `board/static/index.html`, `tests/test_board.py`.
- **Test dictates product copy.** `b7252d1`'s message admits it: *"a line break inside it made the assertion miss. The sentence now wraps after the phrase instead of through it."* Source HTML was re-wrapped, and the sentence rewritten (*"The list scrolls; the buttons…"* → *"…scrolls, and the buttons…"*), so `assertIn(raw, "How projects and tickets relate")` matches. Any HTML formatter breaks this test.

**Judgement — CSS/layout (`index.html` 129–182)**

- **Duplicated Code:** `dialog#dlg-project { width: min(640px, 94vw); }` re-implements the existing `dialog.wide { width: min(900px, 94vw); }` a few lines up. Two idioms for "wider dialog", and the ID rule's specificity silently outranks `.wide`, so `class="wide"` on that dialog would later do nothing.
- **Duplicated Code:** `.projects` hand-rolls a scroll region (`max-height`, `overflow-y`, `padding-right`) that `ul.fs` already provides — but at `26vh` vs `46vh`, so two pickers shrink differently on the same screen. A magic viewport number that ignores content: ~173px ≈ two rows on a 667px phone.
- **Sticky footer clearance:** `dialog .row.actions { padding: 10px 0 2px; }` — 2px below the buttons equals the global `outline-offset: 2px` (`button:focus-visible`), so the Register/submit ring is clipped flush against the dialog edge once the form scrolls. Needs ≥4px.
- **`overflow-x: hidden` on `dialog`** hides the symptom; `min-width: 0` on `.projects`/`.project-row` (correctly added) is the actual fix, so the hidden axis now only clips unbreakable content.
- **List a11y:** `#project-rows` is a bare scrollable `<div>` — no `tabindex="0"`, no role/name; reaching the last row means tabbing through every button.

**Judgement — HTML/JS**

- **Stale comment:** `// for visual checks: /#new opens the ticket dialog` now heads three hash branches; `#projects` is undocumented behaviour.
- **Repeated Switch:** three adjacent `if (location.hash === …)`; two guard with `.catch(() => {})`, the new one is bare — `showModal()` throws `InvalidStateError` uncaught, unlike its neighbours.
- **Tooltip on the wrong element:** `label.title = 'Only the transitions the state machine allows are listed.'` — the `select` takes its name from the label and ignores the label's `title`, so it is mouse-only.
- **Duplicated copy:** `remove.title` restates the visible warning paragraph above the list, making a destructive action's explanation hover-only.

**tests/test_board.py**

- **Divergent Change / Mysterious Name:** `"row actions"` (a CSS class hook) and `"#projects"` (a JS literal) appended to `test_the_board_has_readers_for_reports_threads_and_folders`; neither asserts behaviour — nothing checks the hash opens the dialog or that the footer stays reachable.

**Count:** 2 hard, 9 judgement. **Worst:** `b7252d1` — product copy reshaped to satisfy a substring assertion.


## Links

- Back to [[t3-workflow Index]]
