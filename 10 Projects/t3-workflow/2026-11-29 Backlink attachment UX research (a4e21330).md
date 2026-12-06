---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A91161324-ddf5-4223-8dd6-2a60f8791336%3Adelegate-task%3Aa4e21330-c456-4c5c-a1c1-8b6028afdd90"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-29T03:54:41.627Z"
provider: "pi"
created: "2026-11-29T03:49:39.287Z"
updated: "2026-12-06T03:54:47.861Z"
source: "t3"
generated: true
---

# Backlink/attachment UX research

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-29 03:49 · user

Act as the research sub-agent for this task.

Research task in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow. Do not edit code or commit.

Investigate the best UI for a note detail panel with up to hundreds of backlinks, and for opening/downloading attachments safely in a local web app. Use primary sources only: Obsidian Help (backlinks/search/graph docs), MDN (input type=search, File API, URL.createObjectURL, Content-Disposition, X-Content-Type-Options), W3C WCAG 2.2 (text alternatives, focus, target size, list filtering), and the repo's current code/docs. Answer: (1) search/filter + incremental "show more" vs pagination vs virtualization; recommend one for 200–400 items in a 268px sidebar, with keyboard/accessibility details; (2) whether a backlink list should be a listbox, list, or table; (3) safe browser opening of uploaded PDF/images/text vs arbitrary files, including token handling, same-origin XSS, Content-Disposition, and whether to use a modal preview or new tab; (4) concrete UI copy and states (empty search, count, clear, loading, error). Cite each claim with URL + section. Write findings to `docs/backlink-ux-research.md` in the repo, concise (max ~700 words), and report the path. Do not change production files.

### 2026-11-29 03:49 · assistant

I'll start by reading the repo's current implementation, then check the primary sources.

### 2026-11-29 03:53 · assistant

All sources verified. Writing the doc now.

### 2026-11-29 03:54 · assistant

Research is written to `docs/backlink-ux-research.md` (753 body words + source list; no production files touched).

**Findings**

1. **200–400 backlinks in 268px:** filter + fixed 25–50 window + "Show more". Obsidian's own Backlinks plugin documents a filter field, collapsible groups, sort, and no page controls. Virtualization would require `aria-setsize`/`aria-posinset` and manual focus handling for no gain at 400 rows. Keyboard/a11y: `input type=search` with a real label; `incremental` is WebKit/Blink-only and `search` events are rate-limited, so listen to `input`; keep a visible Clear because Escape/× are browser-specific; focus the first newly revealed link after "Show more" (DOM order must match visual order, SC 2.4.3); rows need `min-height:24px` since 3px gaps fail SC 2.5.8's spacing exception; count in `role="status"` (WCAG's "5 results returned" example).

2. **List, not listbox/table:** APG states a listbox "does not provide an accessible way to present a list of interactive elements, such as links, buttons, or checkboxes." A `<table>` is for tabular data (rows/columns/headers); backlinks have neither.

3. **Attachments — a real finding in the in-progress code:** the server correctly whitelists inline types and sends `nosniff` + `Content-Disposition`, but `openAttachment()` fetches with the token and navigates a popup to a blob URL. A blob URL carries the creator's origin, `fetch` ignores `Content-Disposition`, and `window.open('', '_blank')` omits `noopener` — so an uploaded `.html` renders same-origin HTML that can read the injected token meta and call the API. Fix: force a safe blob type, pass `noopener`, and use an `application/octet-stream` blob + `<a download>` for arbitrary files. Modal `<dialog>` for image/text, new tab for PDF.

4. **Copy/states:** `Showing 25 of 312 backlinks.` / `Showing 25 of 47 matching (312 total).` / `No backlinks match "foo".` + Clear / `Show 25 more` / `Loading note…` / `Could not load this note: <message>.` + Retry (role=alert).

Sources verified live: Obsidian Help Backlinks, MDN (`input type=search`, Content-Disposition, X-Content-Type-Options, Blob URL, `Window.open`, `<a>`, `<table>`), WAI-ARIA 1.2 `aria-setsize`, APG Listbox, and WCAG 2.2 Understanding pages for 1.1.1, 1.3.1, 2.4.3, 2.5.8, 3.3.2, 4.1.3.


## Links

- Back to [[t3-workflow Index]]
