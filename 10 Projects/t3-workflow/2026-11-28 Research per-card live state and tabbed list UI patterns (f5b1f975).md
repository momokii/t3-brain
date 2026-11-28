---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ad8f4227f-f8ff-43f3-82f8-aa25345186c6%3Adelegate-task%3Af5b1f975-c30f-4539-9c16-60a4a4ab588a"
project: "t3-workflow"
status: "running"
settled: false
provider: "pi"
created: "2026-11-28T09:35:11.924Z"
updated: "2026-11-28T09:45:24.650Z"
source: "t3"
generated: true
---

# Research: per-card live state and tabbed/list UI patterns

- Project: [[t3-workflow Index]]
- Status: `running`
- Harness: `pi`

## Transcript

### 2026-11-28 09:35 · user

Act as the research sub-agent for this task.

Read-only research in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow. No threads, no writes.

QUESTION: what is the cheapest honest per-ticket "what is happening right now" line the board can show on every card, and what is the right accessible pattern for a tabbed report modal and a board/list view switch in a static HTML page?

1. Using T3's database read-only, define one query per thread (or one grouped query for many threads) that returns: latest run status, the latest turn item's type/status/updated_at, and whether the thread is waiting for an answer (`pendingRequestCount`?). Quote the indexes used with EXPLAIN QUERY PLAN and measure a busy ticket set (all threads that have a latest run running) — how many rows, query time.
2. For a ticket whose `verifier` thread exists, how to tell "reviewer running" vs "reviewer finished, verdict pending" from the DB. Quote columns.
3. Accessibility: with WAI-ARIA APG unavailable offline, state that explicitly; otherwise cite the tabs pattern (roles, keyboard arrows, focus) and the table semantics for a list view. For a live per-card dot, recommend text plus color (not color alone) and `prefers-reduced-motion`.
4. Measure whether rendering 20-100 rows as a table client-side is cheaper than the 7-column grid (both receive the same JSON); this is [inference] unless measured.
5. Note any risk in exposing per-thread activity in `GET /api/tickets` (payload size, polling frequency, auth).

WRITE exactly one file: `docs/ui-ticket-states.md` with "what the card can say" (queries + measurements), "reviewer state", "tabs pattern", "list view", "risks", "sources". Badge claims. Reply with a 10-line summary and the path.

### 2026-11-28 09:35 · assistant

I'll start by exploring the repo structure and the relevant files.

### 2026-11-28 09:35 · assistant

There's already `docs/ui-live-status.md`. Let me read the relevant existing docs and board code.

### 2026-11-28 09:35 · assistant

Now let me read the current board server code and static page.

### 2026-11-28 09:36 · assistant

No `sqlite3` CLI — Python it is. Let me find the existing `thread_snapshots` helper.

### 2026-11-28 09:36 · assistant

Now let me measure the queries. First a baseline of the current per-thread loop vs one grouped query.

### 2026-11-28 09:38 · assistant

Now measuring client-side render cost with the real CSS in headless Chromium.

### 2026-11-28 09:41 · assistant

W3C APG is reachable — let me fetch the tabs pattern and check the local pattern reference.

### 2026-11-28 09:42 · assistant

All measurements in hand. Writing the document.

### 2026-11-28 09:43 · assistant

Let me verify a few numbers in the doc against fresh measurements before finalizing.

### 2026-11-28 09:45 · assistant

The tree was committed mid-research. Let me re-verify the code and deployment before claiming anything.


## Links

- Back to [[t3-workflow Index]]
