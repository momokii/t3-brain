# Research: a Second Brain view inside the t3-workflow board

Date: 2026-11-28. Question: what is the correct, testable way to add a separate
"Second Brain" menu to the t3-workflow board with a notes index and an Obsidian-style graph?
The target is the board, not the T3 Code application shell.

All claims below were checked against the source that owns them. Search-engine snippets were
not used as evidence.

## 1. What Obsidian's graph actually is

Source: Obsidian Help, *Graph view* (raw Markdown in the official help repository):
<https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/Graph%20view.md>

Verified statements:

- "Graph view is a core plugin that lets you visualize the relationships between the notes in your vault."
- "Circles represent notes, or nodes."
- "Lines represent Internal links between two nodes."
- "The more nodes that reference a given node, the bigger it gets."
- Hover highlights a note's connections; click opens the note; right-click opens its context menu.
- Zoom with the wheel or `+`/`-`; pan by dragging or arrow keys.
- Filters: search files, tags, attachments, existing files only, orphans.
- Groups: search terms assigned a colour.
- Display: arrows, text fade threshold, node size, link thickness, time-lapse animation.
- Forces: center, repel, link force, link distance.
- The **local graph** shows only notes connected to the active note, with a configurable depth.

Implication: "proper graph" means nodes, links, degree-scaled size, zoom/pan, hover neighbours,
filters, colour groups, a local-graph mode and a detail action. A static SVG of dots is not enough.

## 2. Rendering library

Recommended: **Cytoscape.js** (MIT, no external dependencies, canvas renderer, built-in layouts
and gestures, JSON-serialisable graph).

Sources:

- Official site: <https://js.cytoscape.org/> — "A fully featured graph library written in pure JS";
  "Permissive open source license (MIT) for the core Cytoscape.js library"; "No external dependencies";
  "Builtin support for standard gestures on both desktop and touch"; "Fully serialisable and
  deserialisable via JSON". The same page lists Obsidian among projects using it.
- Repository: <https://github.com/cytoscape/cytoscape.js> — MIT license file.
- npm registry metadata: <https://registry.npmjs.org/cytoscape/latest> — version 3.35.0,
  license MIT.

Alternative: **d3-force** (ISC), if a custom canvas renderer is preferred:
<https://github.com/d3/d3-force>. It provides the force simulation but not the interaction,
selection, zoom or layout UI that Obsidian-like behaviour needs; choosing it means writing and
testing more code.

Decision: vendor the pinned Cytoscape UMD build under `board/static/vendor/` with its license,
load it with a normal `<script>` tag, and keep the board build-step-free. No CDN at runtime.

## 3. Obsidian deep links

Source: Obsidian Help, *Obsidian URI*:
<https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Extending%20Obsidian/Obsidian%20URI.md>

Verified: the format is `obsidian://action?param=value`; `open` opens a vault or a file; the
example `obsidian://open?vault=my%20vault&file=my%20note` opens `my note.md`; values must be URI
encoded. The "Open in Obsidian" action in the board is therefore a convenience deep link, not an
embed and not the only way to read a note.

## 4. Accessibility

Source: W3C, *Understanding SC 1.1.1 Non-text Content* (WCAG 2.2):
<https://www.w3.org/WAI/WCAG22/Understanding/non-text-content.html>

Verified requirement: non-text content needs "a text alternative that serves the equivalent
purpose" (SC 1.1.1).

A canvas graph is non-text content. Therefore the list view is not a secondary feature: it is the
text alternative and the keyboard-operable way to reach every note. The graph must have an
accessible name, controls must be real buttons with labels, hover-only information must also be
available on focus/selection, and a selected node must expose its title/backlinks as text.

## 5. The host application

Read from the t3-workflow source (read-only):

- `board/server.py` is a stdlib `ThreadingHTTPServer`; read routes are open, mutating and
  filesystem routes require `X-Board-Token`; the page embeds the token in
  `<meta name="board-token">`.
- `board/static/index.html` is one page with the Kanban board, list view and dialogs. It has a
  sticky header (`.top`), a `?` legend, a Guide link, and hash deep links (`#list`, `#live-…`,
  `#report-…`). There is no router and no top-level navigation today.
- `tests/test_board.py` drives the real HTTP handler with temp databases and a fake T3 CLI.
- `make test` runs the suites; `make check` compiles and runs them.

Implication: add one top-level nav and one `#brain` route; do not introduce a framework or a build
step. Reuse the existing token-aware `api()` helper and dialog/panel conventions.

## 6. The data seam already shipped by brain

`~/brain` now exposes, over its documented CLI contract (`~/brain/docs/contract.md`):

```bash
brain list --json    # path, basename, type, title, project, zone, generated, updated, modified, size
brain graph --json   # nodes {id,label,type,project,zone,generated,degree}, edges {source,target},
                     # unresolved [{target,count}], stats
brain get <path|id|basename> --json
```

Verified against the live vault on 2026-11-28: **363 nodes, 373 edges, 0 unresolved**; the graph
payload is ~173 KB, the list ~139 KB. The graph is undirected for display (one edge per resolvable
wikilink), ignores fenced/inline code and shell-like text, and does not create nodes for missing
targets.

This means t3-workflow must **not** parse wikilinks itself. It consumes this JSON, so there is one
definition of an edge and one place to fix it.

## 7. Decisions

1. **Read-only.** The board never writes to `~/brain`; no `brain put`, no Markdown writes.
2. **Top-level nav, hash route.** `Board` and `Second Brain`; `#brain` is bookmarkable and uses
   the existing hashchange pattern.
3. **Desktop split, mobile tabs.** List left, graph right on wide screens; list first on mobile.
   The list is the accessible text alternative.
4. **Cytoscape.js, vendored.** Pinned 3.35.0, MIT, no runtime CDN, no build step.
5. **Server as a thin proxy.** `/api/brain/notes`, `/api/brain/graph`, `/api/brain/note` invoke the
   brain CLI with a timeout and validate note paths. The board never imports brain internals.
6. **Token-guarded.** All brain endpoints require the existing board token; note bodies are
   private. The page already carries the token.
7. **Cache the two JSON documents briefly.** A 5–15 s in-process cache is enough; the timer updates
   the vault every 15 minutes. Add an explicit refresh control rather than polling hot.

## 8. Limits to state in the UI and the handoff

- No attachments/tags in the first graph; notes and wikilinks only.
- No write/edit action from the board in phase 1.
- The graph is not a replacement for Obsidian; "Open in Obsidian" is a deep link, not an embed.
- 363 nodes is small enough for canvas; a future 10k-node vault needs clustering/WebGL.
- The board host must be able to execute the brain CLI and read `~/brain` (same tailnet host).

## Sources

- Obsidian Graph view: <https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/Graph%20view.md>
- Obsidian internal links: <https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Linking%20notes%20and%20files/Internal%20links.md>
- Cytoscape.js: <https://js.cytoscape.org/> · <https://github.com/cytoscape/cytoscape.js> ·
  <https://registry.npmjs.org/cytoscape/latest>
- d3-force: <https://github.com/d3/d3-force>
- WCAG 2.2 SC 1.1.1: <https://www.w3.org/WAI/WCAG22/Understanding/non-text-content.html>
- Obsidian URI: <https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Extending%20Obsidian/Obsidian%20URI.md>
- Brain contract: `~/brain/docs/contract.md`
- Brain integration research: `~/brain/docs/integration-research.md`
- t3-workflow board: `board/server.py`, `board/static/index.html`, `tests/test_board.py`
