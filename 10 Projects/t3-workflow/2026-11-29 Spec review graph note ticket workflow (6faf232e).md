---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A91161324-ddf5-4223-8dd6-2a60f8791336%3Adelegate-task%3A6faf232e-fc21-4434-a4b2-8caa6b41b312"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-29T03:18:34.317Z"
provider: "pi"
created: "2026-11-29T03:14:40.748Z"
updated: "2026-12-06T03:18:46.976Z"
source: "t3"
generated: true
---

# Spec review: graph/note/ticket workflow

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-29 03:14 · user

Act as the review sub-agent for this task.

Read-only Spec review of the committed change in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 939a67b797e4f868edcca28fe355f25731df5ed3. HEAD: 53d4ccf28660cc17723ac04bffab0c7bd9b358b4. Working tree clean.
Diff: `git diff 939a67b...HEAD` (one feature commit).

Requirements from the current user notes (check each literally):
1. Graph node hover: optional informational popup/modal with general note context (can be enabled/disabled).
2. Graph/menu: explain what each control does, with context, depth examples, local graph vs global difference; functionality must work.
3. "Open in Obsidian" browser behavior must be understood/handled; no need if not useful; note detail must support both proper formatted Markdown and raw copy.
4. Backlinks should be complete and the sidebar must scroll; audit overall UI/UX.
5. Stale "Laying out the graph..." status must clear after layout.
6. Ticket form must be proper input; attachments: multiple files, persist across close/reopen/edit, individual removal, preview, purpose PRD.
7. Test command: default none or custom toggle; when no custom command the model should decide/create/iterate tests; host must still verify.
8. Prompts must ask for best practices and relevant skills; skills used.
9. Overall night/dark mode.
10. No regressions; docs/tests/E2E.

Read docs/usage.md, docs/api.md, docs/second-brain.md, docs/installation.md, board/static/guide.html and the changed code. Report: (a) requirements missing/partial (quote the note); (b) scope creep; (c) requirements implemented wrongly; (d) docs that overclaim or are stale; (e) whether tests actually prove the new behavior. Under 400 words. Do not edit/commit/push.

### 2026-11-29 03:14 · assistant

I'll start by examining the repository state and the diff.

### 2026-11-29 03:18 · assistant

## Spec review — `53d4ccf` vs `939a67b` (read-only, no edits)

**(a) Missing / partial**
- R2 "explain what each control does": the `?` dialog covers labels, arrows, colour, hover, local graph, depth, orphans, fit/reset/re-layout, but not zoom −/+ (nor the list/graph switch), while `docs/usage.md:410` claims "an explanation of every option".
- R3 "proper formatted Markdown": Preview is a small subset (no nested lists, images, or wikilinks) — acceptable, but see (c).
- R5: re-layout handler sets `setStatus('Laying out the graph…')` *after* `graphLayout(true)` (`brain.js:1074-1078`). With `prefers-reduced-motion` (`animate:false`) cytoscape emits `layoutstop` synchronously (verified headless), so `Loaded N notes` is overwritten and never re-cleared → the exact stale status the note targets survives this path.
- R6: thumbnails only for files uploaded in the current session (`attachmentFiles.clear()` on open/edit), so a reopened/edit ticket shows no preview though `usage.md:310` says "the zone shows a thumbnail for images". The localStorage draft is kept after Cancel, silently carrying a PRD into the next unrelated ticket.
- R8: skills are requested in all three prompts; "best practices" appears in none.
- R9: board/graph/preview follow the toggle; `guide.html` only reads the OS media query, no toggle.

**(b) Scope creep** — `markdown_to_html` widened into a general renderer (tables, italics, hr, blockquote, h1–h6) shared with ticket reports, so report rendering changes too; the table path is new surface.

**(c) Implemented wrongly** — table cells are emitted raw in `close_table()` (`store.py:190-193`), bypassing `inline()`/escape: `| <img src=x onerror=alert(1)> |` survives verbatim (verified), and the client parses it with `createContextualFragment` (`brain.js:728`), giving a vault note script execution in the board origin (token is in the page). Also `test_discovery` is never reset on retry/blocked→ready, and state 2 shares the state-1 branch: after a block (or a cleared `test_cmd`) discovery never re-asks, it rereads the old message and blocks again (`watcher.py:920-970`).

**(d) Stale / overclaim** — `docs/usage.md:411` "the raw Markdown in a read-only `<pre>` … The body is rendered as text, never as HTML" and `guide.html:462` "The body is always text, never injected HTML" contradict the new Preview; `docs/second-brain.md:187` "Raw note bodies never arrive as unescaped HTML" is false; "fallback note when Obsidian is not installed" is only a static hint; `docs/test-command-detection.md:225` still says a CLI ticket "blocks at `testing`".

**(e) Tests** — 227+27 pass, but UI behaviour has none: hover card, tabs, theme, status clearing only have element-ID assertions; no case for table escaping, discovery timeout/reset, host running the discovered command, draft/removal/thumbnail; no E2E exists, and `test_docs` only checks links.

Skills: none loaded (read-only spec review; sub-agents not permitted).


## Links

- Back to [[t3-workflow Index]]
