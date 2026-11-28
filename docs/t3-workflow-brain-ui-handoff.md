# Handoff prompt — "Second Brain" menu in the t3-workflow board

Copy the block below into the `[Main] t3-workflow` session. It is self-contained; the target
agent should read the two brain documents named in it before editing.

---

## Mission

Add a separate **Second Brain** destination to the existing t3-workflow board. It must show:

1. a searchable/sortable list of **every note** in the `~/brain` vault, and
2. a proper interactive **graph** of notes and `[[wikilinks]]`, close to Obsidian's Graph view:
   nodes sized by degree, pan/zoom, hover-to-highlight-neighbours, click-to-open, filters,
   colour groups, and a local graph with configurable depth.

This is a read-only integration. Do not add note editing, do not write to `~/brain`, and do not
parse Markdown links yourself: brain already exposes the data contract.

You are working in the existing `t3-workflow` checkout. Keep the current branch/worktree
conventions; do not create a second checkout or touch another thread's files.

## Read first

- `~/brain/docs/t3-workflow-brain-ui-research.md` — sources, Obsidian behaviour, library choice,
  accessibility requirement, and the open limits.
- `~/brain/docs/contract.md` — the vault's public get/list/graph contract.
- `board/server.py` — the stdlib HTTP handler, token check, route dispatch.
- `board/static/index.html` — the single-page board, header, dialogs, hash deep links and
  `api()` helper.
- `tests/test_board.py` — the HTTP-level test pattern (temp databases, fake T3 CLI, token).
- `README.md` — how the board is run and what `make check` covers.

## Non-negotiable constraints

1. **Read-only on brain.** Never call `brain put`, never write a file under `~/brain`, never
   modify brain's database. `git -C ~/brain status` must stay clean with respect to your work.
2. **One source of graph truth.** Consume `brain list --json` and `brain graph --json`; do not
   re-implement wikilink parsing, frontmatter parsing or link resolution in board code.
3. **No new Python packages.** Python 3.12 stdlib only. The board has no build step; keep it that
   way.
4. **Do not change existing board behaviour.** Board/list/hash deep links, ticket dialogs,
   token handling and all existing tests must keep working.
5. **Token-protect every `/api/brain/*` route.** Note bodies are private. The page already
   embeds the token and `api()` sends `X-Board-Token`.
6. **No path traversal / symlink reads.** A note path from the browser is untrusted input.
7. **No innerHTML for note content.** Render Markdown as text (`pre`/`textContent`) or a
   deliberately escaped renderer. Frontmatter and titles are untrusted strings.
8. **Accessibility is part of the feature.** The list is the text alternative to the canvas
   graph; every note must be reachable and openable without the canvas. The graph needs a real
   accessible name and keyboard-reachable controls.
9. **Do not delegate to a different model.** If you use a subagent, use this thread's current
   model, per the global model lock.

## Current facts (verified 2026-11-28)

- Brain vault: `~/brain` (override with `BRAIN_VAULT`).
- Brain CLI: `~/brain/bin/brain` (also installed as `~/.local/bin/brain`; override with
  `BRAIN_BIN`).
- At handoff time the vault had **365 notes, 375 graph edges, 0 unresolved links**. Do not hardcode these numbers
  in tests; derive them.
- `brain graph --json` returns roughly 173 KB; `brain list --json` roughly 139 KB. Both are fast
  enough for an on-demand request with a short cache.
- Graph nodes currently cover notes only, not attachments/tags. State that in the UI.
- The board serves at `http://100.124.184.116:8787` on the tailnet; its token is in
  `~/.config/t3-workflow/board.env`.

## Data contract

Run these against a vault to see the exact shapes:

```bash
brain list --json
brain graph --json
brain get '10 Projects/t3-workflow/t3-workflow Index.md' --json
```

`graph`:

```json
{
  "version": 1,
  "nodes": [{"id": "00 Inbox/Note.md", "label": "Note", "type": "note",
             "project": "", "zone": "00 Inbox", "generated": false, "degree": 3}],
  "edges": [{"source": "00 Inbox/A.md", "target": "00 Inbox/B.md"}],
  "unresolved": [{"target": "missing note", "count": 1}],
  "stats": {"nodes": 365, "edges": 375, "unresolved": 0}
}
```

`list` rows:

```json
{"path": "00 Inbox/Note.md", "basename": "Note", "type": "note", "title": "Note",
 "project": "", "zone": "00 Inbox", "generated": false,
 "updated": "", "modified": "2026-11-28T12:00:00Z", "size": 520}
```

Edges are undirected for display; `degree` counts both directions. `unresolved` links are not
nodes in v1. `zone` is the first path component (`root` for a root note).

## Backend work

Add to `board/server.py`, following its existing style:

```python
BRAIN_VAULT = Path(os.environ.get("BRAIN_VAULT", Path.home() / "brain"))
BRAIN_BIN = os.environ.get("BRAIN_BIN", str(Path.home() / "brain/bin/brain"))
```

Expose class attributes on `Handler` so tests can inject a temp vault and a fake CLI:

```python
Handler.brain_vault = ...
Handler.brain_bin = ...
```

Helper:

- `_brain_json(*args, timeout=10)` runs `[brain_bin, *args, "--json"]` with `shell=False`,
  `env={**os.environ, "BRAIN_VAULT": str(vault)}`, captures output, parses JSON, returns
  `(status, payload)`. Never let a traceback escape; map failures to a one-line 503 JSON error.
- Cache `list` and `graph` for 5–15 seconds in a small dict keyed by path; add a `?refresh=1`
  escape hatch for the UI refresh button. Do not poll in the background.

Routes (all require `_authorised()`; return 401 before invoking the CLI):

| Route | Behaviour |
|---|---|
| `GET /api/brain/notes` | `brain list --json`; JSON array |
| `GET /api/brain/graph` | `brain graph --json`; JSON object |
| `GET /api/brain/note?path=<rel>` | validate and `brain get <rel> --json` |

Note-path validation, before calling the CLI:

1. Reject absolute paths, empty paths, `..` segments and non-`.md` paths.
2. Resolve under `vault`; require `vault == resolved` or `vault in resolved.parents`.
3. Reject `resolved.is_symlink()` and any symlink component.
4. Return 400 on invalid input, 404 when `brain get` says not found, 503 when brain is
   unavailable.

Do not return the local absolute path to the browser; use vault-relative paths.

## Frontend work

### Navigation and routing

- Add a `<nav class="app-nav" aria-label="Sections">` next to the brand with two entries:
  **Board** and **Second Brain**. Use real links (`href="#board"` / `href="#brain"`) or buttons
  with `aria-current="page"`; support browser back/forward via `hashchange`.
- Keep `#list`, `#live-…` and `#report-…` working. `#brain` must be bookmarkable.
- When `#brain` is active: hide board-only controls (ticket/product/filter toolbar) and show a
  brain toolbar; keep the brand, token context, Guide link and global error/toast behaviour.
- Do not autoplay anything that would make the board unusable while the graph loads.

### Layout

Desktop (≥ 1000 px): split view — notes list left (~340 px), graph right, detail panel as a
third column or a modal when a note is selected. Mobile: tabs **List / Graph**, list first;
detail opens as a full-height sheet. All controls must fit at 390 px without horizontal scroll.

### List

- Fetch once from `/api/brain/notes`; filter client-side by search (title/path/project), type,
  project and zone.
- Columns: title, type, project, zone, updated/modified, size. Sort by title/updated/size.
- Clicking a row selects it and loads `/api/brain/note?path=…`.
- Show counts from the payload (“N notes · M links”), empty states and a retry button.
- Keyboard: native table/list semantics, Enter/Space opens, focus visible.

### Graph

Vendor the pinned **Cytoscape.js 3.35.0** UMD build under `board/static/vendor/` with its MIT
license. Load it with a normal `<script>` tag; no runtime CDN and no build step.

Required behaviour:

- Nodes = notes; edges = links; node size grows with `degree`; label = `label`; colour group by
  `zone`/`type` (project index vs thread vs ticket vs report vs manual note).
- Pan/zoom (wheel + drag), fit/reset buttons, and a visible zoom level.
- Hover a node: dim non-neighbours and highlight its edges. Click: select and show the detail
  panel. Double-click (or an explicit button): open the note detail.
- Filters: search text, zone, type, project, “orphans only” / “hide orphans”, labels on/off,
  arrows on/off.
- Local graph: when a node is selected, a “Local graph” toggle shows only neighbours to depth
  1–2; a depth slider changes it. “Global graph” returns to all nodes.
- A “Refresh” button re-fetches graph/list with `?refresh=1`.
- Loading state must not block the list; show a skeleton/spinner in the graph pane.
- When Cytoscape is unavailable, show the list + a clear error; never leave a blank canvas.

Keep the graph readable at a few hundred nodes: run the `cose` layout once, then allow drag; avoid forcing a
re-layout on every filter change unless the user clicks “Re-layout”. Debounce search by ~150 ms.

### Note detail

- Show title, frontmatter as a definition list, and the raw Markdown body in a `<pre>` with a
  copy button. Do not inject HTML.
- Show outlinks and backlinks (compute backlinks from the already-loaded graph; no extra request).
- “Open in Obsidian” link:
  `obsidian://open?vault=brain&file=<encodeURIComponent(path without .md)>`.
  Treat it as an optional convenience; do not make it the only way to read the note.
- Esc closes the panel; focus returns to the triggering list row/node button.

### Accessibility and quality

- The graph container has an accessible name and a text summary near it
  (“N notes, M links; the list is the keyboard-accessible alternative”).
- All graph controls are real buttons/selects with labels; no hover-only actions.
- Maintain visible focus, contrast and dark-mode tokens; reuse the board's CSS variables.
- `prefers-reduced-motion`: skip layout animation and long transitions.
- No console errors, no unhandled promise rejections, no `innerHTML` with note bodies.

## Tests (required)

Extend `tests/test_board.py` with HTTP-level tests; keep the existing suite green.

1. **Auth:** each `/api/brain/*` route returns 401 without `X-Board-Token`, including `note`.
2. **Notes list:** temp brain vault + fake/replaceable brain CLI returns the exact list shape;
   route forwards it.
3. **Graph:** nodes/edges/stats pass through unchanged; an empty vault gives empty arrays.
4. **Note detail:** a valid relative path returns frontmatter/body; traversal (`../`, absolute,
   encoded), non-`.md`, symlink escape and missing file are rejected.
5. **Unavailable:** a failing CLI returns 503 with a one-line error, not a traceback.
6. **Static contract:** `index.html` contains the nav entries, `#brain` route, list and graph
   mounts, and the graph library script; no note body is inserted with `innerHTML`.
7. **Regression:** existing board tests (tickets, list, reports, dialogs, token, layout) still
   pass.

Use a small fixture vault with 3–5 notes and 2–3 links; do not depend on the live `~/brain` in
tests. Keep tests hermetic and parallel-safe.

## Manual verification

1. `make check` — compile + all tests.
2. Start the board on loopback with a token; curl:
   `GET /api/brain/notes`, `/api/brain/graph`, `/api/brain/note?path=…` with and without the
   token; verify 401/traversal/503 cases.
3. Browser: desktop 1440×900 and mobile 390×844. Check nav, list filtering, graph render,
   hover/click/local graph, detail, refresh, empty/error states, dark/light, keyboard-only path.
4. Confirm graph nodes/edges match `brain graph --json` counts and that unresolved links do not
   appear as nodes.
5. Confirm `git -C ~/brain status` is clean; no brain writes.

## Definition of done

- `make check` passes; new tests prove auth, proxy shape, traversal rejection and 503 handling.
- The board has a working **Second Brain** nav entry, list of all notes, and a usable graph with
  the interactions above.
- The list is fully keyboard-accessible and is the documented text alternative to the canvas.
- No brain file is modified; no new Python dependency; no build step.
- Commit(s) on the current t3-workflow branch, with docs/README updated for the new menu and
  endpoints. Include screenshots at both widths and the exact verification commands in the final
  report.

## Deliberately out of scope for this phase

Editing notes, tags-as-nodes, attachment nodes, full-text server-side search, graph clustering at
10k+ nodes, WebGL/3D, and an Obsidian plugin. Do not add them unless the user asks.

---

## Why this shape (for the human, not the target agent)

The graph is only as good as the data seam. Brain now owns `list` and `graph` JSON; t3-workflow
owns transport, presentation and accessibility. That keeps one definition of a link, lets the
board's tests use a fixture instead of the live vault, and avoids a second parser drifting from
brain's checker. The list is not a fallback: WCAG 2.2 SC 1.1.1 requires a text alternative for
non-text content, and a canvas graph cannot be the only path to a note.
