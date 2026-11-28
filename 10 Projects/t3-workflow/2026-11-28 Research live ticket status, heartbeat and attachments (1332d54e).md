---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ad8f4227f-f8ff-43f3-82f8-aa25345186c6%3Adelegate-task%3A1332d54e-ecf5-4509-8981-08707c650ecf"
project: "t3-workflow"
status: "running"
settled: false
provider: "pi"
created: "2026-11-28T09:05:49.644Z"
updated: "2026-11-28T09:05:50.546Z"
source: "t3"
generated: true
---

# Research: live ticket status, heartbeat and attachments

- Project: [[t3-workflow Index]]
- Status: `running`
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


## Links

- Back to [[t3-workflow Index]]
