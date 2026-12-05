---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Acae3d832-43c2-4366-ac26-45f5a2fe163c%3Adelegate-task%3A8bdc0793-0ac4-4ee4-907f-e4334b082269"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T15:00:20.474Z"
provider: "pi"
created: "2026-11-28T14:56:40.967Z"
updated: "2026-12-05T15:00:29.298Z"
source: "t3"
generated: true
---

# Spec review: Second Brain feature commit

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 14:56 · user

Act as the review sub-agent for this task.

Read-only Spec review of the committed Second Brain change in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 5fb910e6909206284a7ea0f832cd192245562e70. Current HEAD: cd709b9cc89f3f70c73ed4674ae9b2c85736cb3e. Working tree clean.
Diff command: `git diff 5fb910e...HEAD` (three-dot).
Commits: 65acea4 and cd709b9 (Second Brain board view + label fix).

Spec sources (read fully):
- /home/kelanach/brain/docs/t3-workflow-brain-ui-handoff.md
- /home/kelanach/brain/docs/t3-workflow-brain-ui-research.md
- /home/kelanach/brain/docs/contract.md
- The user request being checked: add a separate "Second Brain" destination with a note list and interactive graph, read-only, token-protected, no writes to ~/brain, no own wikilink parser, no new Python dependency, no regression of existing board routes/dialogs/token. Requirements: nav Board/Second Brain, #brain bookmarkable while #list/#live-*/#report-* and dialogs keep working; graph node size by degree, pan/zoom, hover, click detail, filters zone/type/project/search, local depth 1-2, fit/reset; desktop split and mobile List/Graph tabs with keyboard-accessible list as text alternative; GET /api/brain/notes, /graph, /note?path= token-guarded, path traversal/symlink rejection, shell=False, timeout + 503; tests for auth/proxy/traversal/503/static mount and old tests green; vendored Cytoscape.js 3.35.0 MIT UMD; make check green; UI at 1440 and 390; screenshots; git -C ~/brain clean.

Report: (a) spec requirements missing or partial (quote the spec line); (b) behaviour in the diff not asked for / scope creep; (c) requirements that look implemented but are actually wrong; (d) specifically state whether the change is confined to the integration or modifies unrelated board behaviour, with file/line evidence. Under 400 words. Do not edit, commit, push, or run destructive commands.

### 2026-11-28 14:56 · assistant

I'll start by reading the spec sources and the diff.

### 2026-11-28 15:00 · assistant

## Spec review — Second Brain (5fb910e → cd709b9)

**(a) Missing / partial**

1. `"colour group by zone/type (project index vs thread vs ticket vs report vs manual note)"` — colour is zone/project only; type never groups (`board/static/brain.js:122-128`, guide admits "project inside `10 Projects`, zone elsewhere"). A `type` filter exists, so the control implies a grouping that does not happen.
2. `"Loading state must not block the list; show a skeleton/spinner in the graph pane."` — list and graph are one `Promise.all` (`brain.js:746`), so no row renders until the graph lands.
3. `"a depth slider changes it"` — a two-option `<select>` (`index.html:521`); depth 1–2 is satisfied, the control type is not.
4. `"Reuse the existing token-aware api() helper"` (research §5) — `brain.js:13,66-67` re-reads `meta[name=board-token]` and re-implements `fetch`. Correct, but the token seam is now duplicated.
5. Spec test 5 says "HTTP-level": the timeout test calls `board.brain_json` directly (`tests/test_board.py::test_brain_timeout_is_503`), not the route. `"tests for auth/proxy/traversal/503/static mount"` are otherwise present and real.

**(b) Not asked for**

- `--brain-vault`/`--brain-bin` flags (`server.py:1035-1036`): harmless, but beyond the `Handler.brain_vault` injection the handoff specified.
- `.js`/`.css` MIME lines in the shared static path (`server.py:399-400`).
- `brain_note_path` rejects any component starting with `-` (`server.py:245`) — not a spec rule; makes a legitimate `-draft.md` unservable.
- Board's 15 s auto-refresh skipped on `#brain` (`index.html:2427`), footer and `main > .hint` hidden (`index.html:279-280`), `.counts`/all `.controls` hidden (`index.html:278`) — the spec asked only for the ticket/product/filter toolbar; the header **Guide** link disappears and is replaced by an in-view link.
- Unreferenced artifact `board/static/shots/brain-mobile-list.png`.

**(c) Looks implemented, actually wrong**

- A **graph** 503/500 hides the whole **list**: the catch calls `showListError(message)` (`brain.js:772`, `714-720`), contradicting "when Cytoscape is unavailable, show the list + a clear error" and the text-alternative claim.
- `innerHTML`: confirmed absent from `brain.js`; note bodies go through `textContent` (`brain.js:672`).

**(d) Confined to the integration**

Yes. `index.html` is +330/−3: the only edits to existing code are the deep-link extraction (`index.html:2392-2425`), which preserves `#list`/`#live-*`/`#report-*`, and the interval guard (`:2427`). `server.py` adds helpers/routes/class attrs; `_authorised`, `_fs` and ticket routes are untouched. `make check`: 215 board + 27 bridge tests OK (skipped=2); `git -C ~/brain status` clean.

Skills used: none (read-only review; no matching loaded skill).


## Links

- Back to [[t3-workflow Index]]
