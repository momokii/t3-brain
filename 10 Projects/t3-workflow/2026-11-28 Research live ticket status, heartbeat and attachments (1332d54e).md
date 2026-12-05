---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ad8f4227f-f8ff-43f3-82f8-aa25345186c6%3Adelegate-task%3A1332d54e-ecf5-4509-8981-08707c650ecf"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T09:14:22.039Z"
provider: "pi"
created: "2026-11-28T09:05:49.644Z"
updated: "2026-12-05T09:15:20.979Z"
source: "t3"
generated: true
---

# Research: live ticket status, heartbeat and attachments

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 09:05 · user

Act as the research sub-agent for this task.

Read-only research in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow. Do not start threads, do not modify T3's database, no network.

QUESTION: what can the board show LIVE about a running ticket, without inventing data, and what are the measurable costs?

1. T3 database read-only (`file:~/.t3/userdata/statev2.sqlite?mode=ro`): identify where a thread's conversation lives (`orchestration_v2_projection_messages`, `_turn_items`, `_runs`, `_provider_turns`). Dump the columns relevant to showing the last N messages with role/text/time, and quote 2 trimmed rows from an existing thread. State how many rows a live thread accumulates and whether a simple `order by` gives a usable log.
2. The CLI path: `t3 thread show <id> --json --messages N` — how many messages does it return, what latency did you measure (time it 3 times on a real thread), and does it include a running run's partial messages or only completed ones? Quote the keys.
3. Watcher liveness: the service path is `watcher.py --loop` (read `watcher.py` `loop()`/`step()`), state is in `~/.local/state/t3-workflow/tickets.sqlite`. What is the cheapest honest heartbeat the watcher could write each tick (file vs sqlite row), and how should the board compute "last check / next check"? Quote the loop interval code and the service unit's restart policy.
4. UI practice for this board (static HTML, no framework): for a live log modal, what update cadence and what failure behaviour are appropriate (poll interval, stop on close, backoff when the server errors, `prefers-reduced-motion`, `aria-live` vs a manual refresh)? Cite WAI-ARIA APG pages only if you have them offline; otherwise say "not available offline" and give your [inference] with reasoning.
5. File attachments by drag-and-drop into a browser page: what does the File API expose (name, size, no absolute path — verify against the WHATWG File API spec if present offline, else state it is [inference]), and what does that imply for passing a path to `t3 thread send` (text only)? Recommend the smallest honest upload endpoint (size limit, filename handling, storage location) for a stdlib-only server.

WRITE exactly one file: `docs/ui-live-status.md`, sections: "what is measurable", "live log options" (DB vs CLI, with latency), "heartbeat design", "upload design", "accessibility/polling", "sources". Badge [measured]/[code]/[schema]/[inference]; invent nothing. Reply with a 10-line summary and the path.

### 2026-11-28 09:05 · assistant

I'll start by exploring the repo structure and the data sources in parallel.

### 2026-11-28 09:05 · assistant

Database is 1.7 GB — I'll query carefully with read-only mode and `LIMIT`. Let me inspect the schema and the watcher loop in parallel.

### 2026-11-28 09:05 · assistant

No `sqlite3` CLI — I'll use Python's `sqlite3` with a read-only URI.

### 2026-11-28 09:06 · assistant

Now the schema for the message/run tables, plus row counts (careful — 1.7 GB DB).

### 2026-11-28 09:06 · assistant

Now row counts and a real thread to quote from.

### 2026-11-28 09:06 · assistant

3 runs are `running` right now — perfect for testing partial-message availability.

### 2026-11-28 09:06 · assistant

Now: indexes, a real conversation, and timing a "last N messages" query.

### 2026-11-28 09:06 · assistant

Good — there's a `(thread_id, created_at)` index. Now measuring query latency and quoting real rows.

### 2026-11-28 09:06 · assistant

Now let me test whether live content actually advances mid-run, and what turn_items carries.

### 2026-11-28 09:07 · assistant

Critical finding forming: `messages` looks frozen while `turn_items` advances. Let me verify against wall-clock and then test the CLI path.

### 2026-11-28 09:08 · assistant

The run is genuinely live (items advancing, run still `running`). Now the CLI path — 3 timed runs.

### 2026-11-28 09:08 · assistant

CLI costs ~1.2 s and ~298 MB RSS, and message keys are only `role`/`runId`/`text` — no timestamps. Now testing it against the *live* thread.

### 2026-11-28 09:08 · assistant

CLI confirms: same 5 messages, no partial content, but `thread.status = "running"`. Now the watcher-state side.

### 2026-11-28 09:08 · assistant

There's already a `write_heartbeat` and a `pollLive`. Let me read those exact regions.

### 2026-11-28 09:08 · assistant

Line numbers shifted between greps — let me check whether the file changed under me, and read the current loop.

### 2026-11-28 09:09 · assistant

Another process is actively editing this repo (working tree dirty). I'll snapshot exact bytes for every quote. Now the heartbeat file + config.

### 2026-11-28 09:09 · assistant

`watcher.json` doesn't exist yet — the running process predates the heartbeat code. Let me confirm and measure both heartbeat costs.

### 2026-11-28 09:09 · assistant

Key nuance found: `write_heartbeat` runs *after* `step()`. Let me measure how long a step can legitimately run, and test CLI limits.

### 2026-11-28 09:09 · assistant

Now end-to-end cost of a *fresh process* doing the DB read (what an endpoint would actually pay), and the existing `/live` endpoint.

### 2026-11-28 09:09 · assistant

T-0003 is `in-progress` and its thread is the one I measured running. Testing that.

### 2026-11-28 09:09 · assistant

Both routes return the same 404 — the running board predates the `/live` code (started 15:52, server.py edited 16:06). Verifying it's otherwise alive, and checking offline specs.

### 2026-11-28 09:10 · assistant

No offline APG or WHATWG spec — but the skill ships local WCAG references. Let me check what's citable locally, plus a DOM typings source for `File`.

### 2026-11-28 09:10 · assistant

A local `lib.dom.d.ts` gives me citable `File` typings. Extracting.

### 2026-11-28 09:10 · assistant

Now the existing board UI behaviour, to ground the polling section in what's already there.

### 2026-11-28 09:11 · assistant

Important: the working tree already has a drag-and-drop upload (`/api/attachments`). Let me read both sides of it.

### 2026-11-28 09:11 · assistant

Now the exact upload handler, including its size limit and filename sanitising.

### 2026-11-28 09:11 · assistant

Final measurement batch: live-thread rows to quote, turn_item shapes, and the cost of ordering by `updated_at`.

### 2026-11-28 09:11 · assistant

Let me confirm where the heartbeat already surfaces in the API, then I'll write the doc.

### 2026-11-28 09:12 · assistant

The repo is being edited live; let me re-locate `pollLive` in its current form before quoting it.

### 2026-11-28 09:12 · assistant

One last check to characterise the insert-then-update behaviour honestly.

### 2026-11-28 09:12 · assistant

I have everything measured. Writing the document.

### 2026-11-28 09:13 · assistant

Tree is clean now — the other process committed mid-research. Let me verify my snapshot note is still accurate.

### 2026-11-28 09:13 · assistant

The other process committed exactly the code I studied as `e0b7fae`. Let me re-verify the deploy state and correct my snapshot line.

### 2026-11-28 09:13 · assistant

Confirmed: both services still predate the commit. Updating the snapshot paragraph for accuracy.

### 2026-11-28 09:14 · assistant

Final check that only my file is added and the doc is well-formed.

### 2026-11-28 09:14 · assistant

Wrote `docs/ui-live-status.md` (591 lines, 100 badges: 34 measured / 35 code / 6 schema / 25 inference).

1. **Live channel is `turn_items`, not `messages`** — over 12 s and 60 s a running run's messages were byte-identical while turn items went 96→100→103; `streaming` is 0 on all 5,420 rows.
2. **DB log is cheap**: `order by created_at desc limit 12` uses `messages_thread_created_idx`, `1.4 ms` in a fresh process, `7,675 B`.
3. **CLI is not**: `t3 thread show --json --messages N` = `0.90–1.23 s` and **~299 MB RSS** per call, scaling with process start not message count (5→100 messages costs +0.27 s).
4. **CLI drops timestamps** — messages carry only `role`/`runId`/`text`; `thread` carries `status`/`latestItemId`/`activeRunId`. No partial content on a `running` thread.
5. **`updated_at` is not a cursor**: 3,425/5,447 rows rewritten after insert, median gap 3.1 s but max 28,711 s.
6. **Heartbeat already exists and is the cheapest honest option**: atomic 131 B file, `0.094 ms` median vs `0.488 ms` for a WAL sqlite row.
7. **Honesty bug found**: `write_heartbeat` runs *after* `step()`, and a tick can legitimately run 1,800 s (`TEST_TIMEOUT`) — so `stale > 360 s` would accuse a healthy watcher of stalling.
8. **Uploads need a host path**: `File` exposes `name`/`size`/`type` — "the path is excluded from this property" — and `t3 thread send` is text-only, so the existing 20 MB `/api/attachments` (sanitised name, uuid prefix, state dir) returning a path is the right bridge.
9. **a11y defect**: `pollLive` rebuilds the whole log every 5 s inside `role="log" aria-live="polite"`, re-announcing the conversation; APG unavailable offline, so the fix is `[inference]` — silent log, separate `role="status"` line.
10. **Nothing is deployed**: `e0b7fae` (committed mid-research, 16:12:05) has `/live` + `/api/attachments`, but board (`15:52:53`) and watcher (`13:39:11`) both predate it and still 404; `watcher.json` is absent.

Skills used: none matched (research/documentation task; `documentation-and-adrs` not round-tripped into the write).


## Links

- Back to [[t3-workflow Index]]
