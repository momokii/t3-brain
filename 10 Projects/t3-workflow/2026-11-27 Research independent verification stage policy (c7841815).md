---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Aaebf863a-81e5-480a-ba49-e522ac7335a1%3Adelegate-task%3Ac7841815-087f-4020-a189-e68c5ec78c8e"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-27T15:11:27.062Z"
provider: "pi"
created: "2026-11-27T14:53:34.477Z"
updated: "2026-12-04T15:11:51.202Z"
source: "t3"
generated: true
---

# Research: independent verification stage policy

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-27 14:53 · user

Act as the research sub-agent for this task.

You are a research agent working read-only in the repository /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow (Python 3.12, stdlib only, ticket queue that drives T3 Code threads).

GOAL: investigate, end to end and against primary sources, how this app should implement an INDEPENDENT VERIFICATION stage: after a ticket's dev thread finishes and the host test stage passes, a SECOND agent thread driven by a DIFFERENT model re-checks the work in a fresh context ("fresh reviewer"), and the ticket only reaches `done` when that reviewer accepts; on rejection the ticket goes back to the dev thread with the reviewer's findings, up to a bounded number of attempts.

Write your findings to exactly one new file: docs/independent-verification.md. Do not modify any other file, do not commit, do not push.

PRIMARY SOURCES to check (cite the exact file path + line, command + its output, or sqlite table/column for every claim):
1. The local T3 CLI: `~/.local/bin/t3` (version under ~/.t3/runtime/versions/). Run `t3 --help`, `t3 thread --help`, `t3 thread start --help`, `t3 thread send --help`, `t3 thread show --help`, `t3 thread list --help`, and any other subcommand that could create/steer/read a thread. Record which flags exist (provider, model, title, json, worktree/branch, runtime mode, parent/lineage, options).
2. T3's own database, READ ONLY (`file:~/.t3/userdata/statev2.sqlite?mode=ro`): tables `orchestration_v2_projection_threads`, `_provider_threads`, `_provider_turns`, `_runs`, `_run_attempts`, `_messages`, `_turn_items`, `orchestration_command_receipts`. Answer: (a) how a thread records provider+model, (b) whether a thread can carry a parent/lineage (so a verifier thread can be visibly a child), (c) whether any table stores token usage / cost per run or per turn — inspect column names and a `payload_json` sample; if usage is absent, say so plainly, (d) how a finished turn's final assistant message is addressed (so the watcher can read a verdict).
3. This repo's code: watcher.py (stages, sync, test, release, limits), tickets/store.py (TRANSITIONS, events, approvals, proof, report), tickets/catalog.py (harness/model catalogue), board/server.py, docs/architecture.md, docs/usage.md, AGENTS.md, RESEARCH.md, REVIEW.md. Identify the existing seams a verifier stage would use and the invariants it must respect (state machine transitions, one ticket one thread, exit-code test gate, no invented models).
4. Any T3 Code documentation or agent-facing docs present on this machine that describe subagents/delegation (`~/.t3/`, `~/.pi/agent/*.md`, installed packages under `~/.pi/agent/install/`), only if they are first-party descriptions of the mechanism.

ANSWER THESE QUESTIONS, each with evidence or an explicit "not available":
A. Can a verifier thread be started with a chosen provider+model from the CLI, and what is the exact command shape and JSON output?
B. What context can the verifier receive without a model summarising it for it: working-tree diff, ticket body, test proof, branch name, file list? Which of these are obtainable deterministically from git/host, and which would need the dev model to write prose?
C. Can the verifier run in a separate checkout/worktree so it cannot damage the dev tree, and how does T3 express that? What breaks if it reuses the same checkout?
D. How can the parent read the verdict deterministically: thread status, last assistant message, structured output? Propose the smallest honest contract (e.g. the verifier must end its reply with a single line `VERDICT: ACCEPT` / `VERDICT: REJECT` plus reasons) and say what is enforced vs merely prompted.
E. Is per-run token/cost evidence exposed anywhere? If yes, exact table/column/CLI field. If no, say "not available" and state what the honest alternative is (wall-clock, attempt count).
F. Concurrency and limits: can two threads of the same project run at once (one dev, one verifier

… (dipotong, 5619 karakter)

### 2026-11-27 14:53 · assistant

I'll start by surveying the repo and the T3 CLI in parallel.

### 2026-11-27 14:55 · assistant

Now the repo code.

### 2026-11-27 15:11 · assistant

Written: **`docs/independent-verification.md`** (801 lines). Only that file is new; nothing else touched, nothing committed.

1. **A — yes**: `t3 thread start <project> - --provider P --model M --json` → `{threadId, projectId, runId}`; `--wait --json` → `{threadId, runId, status, reply, error}`, exit 1 fail / 2 needs-input. No flag for options, runtimeMode, interactionMode, parent, or attachments (verified in `--help` *and* in the CLI source embedded in the 0.1.9 binary).
2. **B**: deterministic context = ticket row + `proof` + `git status` + `git diff` (+`git add -N` for new files); branch is `NULL` until release. Hard cap found: prompts are limited to 120 000 chars; this repo's dirty diff measured 91 386 bytes.
3. **C — yes but wrong tree today**: the dev works uncommitted in the project folder (commit happens in `release()`), and a measured scratch test shows a worktree from `HEAD` does not contain uncommitted edits. Verifier must run in the project folder, or the commit must move before verification.
4. **D**: verdict is text — `t3 thread show --json --messages N` + the launch `runId`; no structured-output channel exists (`runtime_requests.kind` only `command|user_input`). Contract: last non-empty line `VERDICT: ACCEPT|REJECT`; enforced = run completed, regex, runId match, different model, `runCount == 1`; everything else is prompted.
5. **E**: not available via CLI; in the DB only at `provider_turns.payload_json.tokenUsage`, and the counters are cumulative (measured deltas), so per-turn cost needs subtraction. Honest fallback: wall-clock + attempt count.
6. **F**: two runs of the same project ran concurrently (measured); T3 has no per-project cap; `maxConcurrent` counts `in-progress` only. Recommend non-blocking verifier (no `--wait`) in `review`, `maxAttempts=2`, 45 min cap.
7. **G/H**: 13-row decision table using only existing `TRANSITIONS`, all verification inside `review` (its exits are exactly `done|in-progress|blocked`); 9 migration columns + 9 event kinds + one report section; flagged that `write_report()` passes no T3 link today.
8. Recorded drift: `[LULUS]` → `[PASS]` landed mid-research (commit `158828b`) while live ticket rows still hold `[LULUS]`.
9. Every sentence is badged `[measured]` / `[code]` / `[schema]` / `[inference]`; no flag or column is invented, and 8 open questions for the owner close the document.


## Links

- Back to [[t3-workflow Index]]
