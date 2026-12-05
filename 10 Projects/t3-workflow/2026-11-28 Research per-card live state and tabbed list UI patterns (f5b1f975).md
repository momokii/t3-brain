---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ad8f4227f-f8ff-43f3-82f8-aa25345186c6%3Adelegate-task%3Af5b1f975-c30f-4539-9c16-60a4a4ab588a"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T09:51:38.257Z"
provider: "pi"
created: "2026-11-28T09:35:11.924Z"
updated: "2026-12-05T09:52:21.846Z"
source: "t3"
generated: true
---

# Research: per-card live state and tabbed/list UI patterns

- Project: [[t3-workflow Index]]
- Status: `completed`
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

### 2026-11-28 09:47 · assistant

A live contradiction appeared. Let me verify it before writing it up.

### 2026-11-28 09:49 · assistant

Significant finding — the newly committed implementation is much slower. Let me get the plan.

### 2026-11-28 09:50 · assistant

Now updating the doc to match the committed state and report the measured cost regression.

### 2026-11-28 09:51 · assistant

Done. Final verification of the deliverable:

### 2026-11-28 09:51 · assistant

`docs/ui-ticket-states.md` — 643 lines, six sections, 135 badged claims (56 measured, 40 code, 25 inference, 12 schema, 6 spec).

1. **The line**: one `with ids(… values )` query returns latest `runs.status`, last `turn_items.type/status/updated_at`, and a `runtime_requests` pending count — **1.27 ms / 100 ids, 0.021 ms for the 4 ids a real board has**, every access an index seek (plans quoted).
2. **Busy set** (latest run running): **2 threads, 0.016 ms**, 626 B; the `runs_recovery_idx` partial index answers "who is working" in **0.0118 ms** without a ticket list.
3. **The committed query is the slow one**: `acb4366`'s `row_number()` shape reads every turn item via `thread_run_idx` and sorts them — **137.6 ms / 100 ids, 39.5 ms at today's 4** — ~108× the correlated form; `INDEXED BY` doesn't help (160 ms), `max(ordinal)` does (14.9 ms).
4. **Don't show a line on a finished card**: 85/100 busiest threads end on `checkpoint`, `relativeTime` renders `192h ago`, and right now **two `done` tickets share a running thread** so both cards claim `thread running`.
5. **Reviewer state**: `verify_verdict=''` conflates "typing" and "answered, watcher hasn't looked"; the T3 latest `runs.status` splits them — `completed` + empty verdict = *verdict pending*, measured to last **64.03 s** on `T-0003`.
6. **APG was reachable** (`HTTP 200`), so the tabs pattern is cited, not reconstructed; the shipped implementation matches it except panel focusability — **fixed in `acb4366`** (`panel.tabIndex = 0`).
7. **List view**: needs `<caption>` + `scope="col"` (cited W3C); measured table vs 7-column grid: **11.1 ms vs 18.0 ms at 100 rows**, 1.3× fewer nodes, 0.5–0.6× scroll height; paint unmeasured.
8. **Patch, don't rebuild**: rewriting 100 state lines costs **1.6 ms** against 18.0 ms for a full re-render; the dot carries text *and* colour, `waiting` is already text-only.
9. **Risks**: payload +21 % (126,909 → 153,614 B at 100 tickets), the shipped query costs **≈275 ms per 15 s poll** at 200 ids, `GET /api/tickets` is tokenless, and `payload_json` must never be selected.
10. Skills: none loaded — this was read-only measurement work with no code change, so the doc-writing skill had nothing to steer; sources cite `w3.org/WAI/ARIA/apg/patterns/tabs/`, `w3.org/WAI/tutorials/tables/one-header/`, `statev2.sqlite` schema+plans, and the repo files at `acb4366`.


## Links

- Back to [[t3-workflow Index]]
