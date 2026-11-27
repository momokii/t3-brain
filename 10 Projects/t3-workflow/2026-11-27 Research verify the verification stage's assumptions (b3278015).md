---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A06f3fbf2-9eee-4c53-b361-2904dabc87f9%3Adelegate-task%3Ab3278015-b53b-494f-8ca9-429b294a9f62"
project: "t3-workflow"
status: "running"
provider: "pi"
created: "2026-11-27T16:40:42.762Z"
updated: "2026-11-27T16:53:25.259Z"
source: "t3"
generated: true
---

# Research: verify the verification stage's assumptions

- Project: [[t3-workflow Index]]
- Status: `running`
- Harness: `pi`

## Transcript

### 2026-11-27 16:40 · user

Act as the research sub-agent for this task.

Read-only research task in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow (Python 3.12, stdlib only; drives T3 Code through the `t3` CLI). Do not start any thread, do not write to T3's database, no network.

PURPOSE: the repository just gained a verification stage (`watcher.py`: `verification_step`, `start_verification`, `verifier_reply`, `parse_verdict`). It assumes four things about real `t3` output. Verify each against existing threads only, and report exactly what the CLI returns.

1. `t3 thread start <project> - --provider P --model M --json` is assumed to print JSON with `threadId` and `runId`. Check the CLI source embedded in `~/.t3/runtime/versions/0.1.9/t3` (`strings`, search for the struct/keys around the start command) and any documentation on this machine. Quote the exact keys and the exit codes. If `runId` is not guaranteed, say so and explain what the watcher should store instead.
2. `t3 thread show <id> --json --messages N` is assumed to return `{"thread": {...}, "messages": [...]}` where each message has `text`. Measure the real shape on 2-3 existing threads (pick recent `mcp:` and `thread:` ids from `select thread_id, title from orchestration_v2_projection_threads where deleted_at is null order by created_at desc limit 5`, read-only sqlite). Report the top-level keys, the message item keys, how the assistant's final text is represented, and whether `--messages N` counts turns or items. Quote a trimmed real payload.
3. `thread show` status values are assumed to be `preparing|queued|starting|running|waiting|completed|failed|cancelled|interrupted|idle`. Enumerate the values actually present in the database and in the CLI literals; name any extra or missing value, and what the watcher does today with an unknown status (read `watcher.py` before answering).
4. The watcher parses the reviewer's verdict as the last non-empty line matching `VERDICT: ACCEPT|REJECT` (case-insensitive). Check whether assistant messages keep their literal newlines and trailing whitespace through `thread show --json` (markdown is expected). If the final line can be transformed (wrapped, stripped, appended with a summary), say how, and recommend the most robust parse that still refuses prose.

ALSO assess one design gap you may find: `verification_step` stores `verify_run_id` but never compares it with the thread's latest run. If a reviewer thread gets a second turn, does `thread show` expose a run id or `runCount` that would let the watcher refuse a stale verdict? Quote the field.

WRITE exactly one file: `docs/verification-assumptions.md`, with sections "what was measured" (commands + trimmed output), "what the code assumes", "gaps and recommended changes" (a table: assumption, measured, verdict, smallest fix), and "sources" (file:line, command). Badge every claim [measured]/[code]/[schema]/[inference]; invent nothing; no thread creation. Reply with a 10-line summary and the file path.

### 2026-11-27 16:40 · assistant

I'll start by reading the relevant code, then measure against the real CLI and database.

### 2026-11-27 16:53 · assistant

Now fixing the four citation inaccuracies I found while re-checking:


## Links

- Back to [[t3-workflow Index]]
