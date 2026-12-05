---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ababe239d-c52c-4f1e-b5a7-ac07cfa8a63a%3Adelegate-task%3A4169f151-6f6a-4da4-bf96-80a43664b8ad"
project: "t3-workflow"
status: "failed"
settled: true
settled_at: "2026-11-28T11:32:41.025Z"
provider: "pi"
created: "2026-11-28T11:29:31.965Z"
updated: "2026-12-05T11:33:24.181Z"
source: "t3"
generated: true
---

# Research: answering a waiting thread and timezone display

- Project: [[t3-workflow Index]]
- Status: `failed`
- Harness: `pi`

## Transcript

### 2026-11-28 11:29 · user

Act as the research sub-agent for this task.

Read-only research in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow. No threads, no writes.

QUESTION: a ticket's thread can stop because T3 reports `waiting` (the agent asked a question). What is the honest, measured way for a board to let the owner answer and resume, without duplicating the ticket prompt?

1. T3 DB read-only: what marks a thread as waiting for user input (`runs.status`, `runtime_requests.kind`, `pendingUserInputCount`, `turn_items.type`)? Quote the columns/rows. Does `t3 thread send` resume it, and does the ticket need any state change to avoid the watcher sending the prompt again?
2. Read `watcher.py` (`sync_threads`, `run_once`, `verification_step`) and `tickets/store.py` (`TRANSITIONS`, `claim`). What happens today when a thread is `waiting`? Which transition would resume a blocked ticket without sending the prompt a second time (is `ready` + claim enough)?
3. Distinguish implementations: the dev thread asking vs the reviewer asking. Can one endpoint answer both, and what identifies which thread waits? Quote the code/data.
4. Timezone: the board renders UTC ISO strings. Is there a T3 field with a timezone, and what does the OS report (`timedatectl`, `date +%Z`)? Recommend the smallest client-side selector (Intl list) and what must stay UTC in the API.
5. Whether renaming a thread from the CLI is possible (`t3 thread --help`), for marking automation-created threads in T3's own sidebar.

WRITE `docs/ui-answering-and-timezone.md`: measurements, the resume state machine, timezone recommendation, naming constraints, sources. Badge claims. Reply with a 10-line summary and path.

### 2026-11-28 11:29 · assistant

I'll start by orienting in the repo and checking T3's data model in parallel.

### 2026-11-28 11:30 · assistant

Prior research exists in `docs/ui-ticket-states.md`. Let me measure the live DB directly.

### 2026-11-28 11:30 · assistant

No `sqlite3` CLI; using Python read-only (repo is stdlib-only anyway).

### 2026-11-28 11:30 · assistant

Zero `waiting` runs live — but 85 resolved `user_input` requests are the historical evidence. Let me mine those.

### 2026-11-28 11:30 · assistant

`t3 thread` has no `rename` — that's already a finding. Let me confirm and read the request payloads.


## Links

- Back to [[t3-workflow Index]]
