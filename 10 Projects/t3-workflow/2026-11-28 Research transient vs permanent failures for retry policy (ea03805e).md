---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Afd8ae846-c213-4d51-b917-2e10d62ab653%3Adelegate-task%3Aea03805e-9644-448f-9ff6-b93d361ab99a"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T02:44:07.138Z"
provider: "pi"
created: "2026-11-28T02:30:34.858Z"
updated: "2026-12-05T02:44:09.501Z"
source: "t3"
generated: true
---

# Research: transient vs permanent failures for retry policy

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 02:30 · user

Act as the research sub-agent for this task.

Read-only research in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow. Do not start threads, do not write to T3's database, no network.

QUESTION: when a dev thread fails (provider error, rate limit, timeout, crash), what does this machine actually record, so a watcher can tell a TRANSIENT failure (retry is right) from a PERMANENT one (retry would loop forever)?

Investigate against primary sources only:

1. `~/.t3/userdata/statev2.sqlite` (read-only): tables `orchestration_v2_projection_runs`, `_run_attempts`, `_provider_turns`, `_threads`, `orchestration_events`, `orchestration_v2_effect_outbox`. Dump the columns, then find real failed/cancelled/interrupted runs (`select run_id, status, … from … where status in ('failed','cancelled','interrupted','rolled_back') limit 10`) and quote the error fields: is there an error message, an error code, a retryable flag, an attempt number? Show trimmed payload_json keys, not the whole blob.
2. The `t3` CLI 0.1.9: does `thread show --json` expose an error for a failed run (which key)? Does any command expose run attempts or a retry counter? Quote the embedded source lines (strings around `runId`, `error`, `attempt`).
3. This repository: `watcher.py` (dev stage, sync stage, test stage, verification stage) and `tickets/store.py`. Enumerate every place that currently moves a ticket to `blocked` on a failure, with the exact note string, and say for each whether the failure is plausibly transient. This is the list a retry policy has to replace.
4. The T3 agent instructions on this machine (the orchestration text injected by T3, `~/.t3/caches/pi-t3-mcp-extension.ts`, and `AGENTS.md` here) for any statement about retrying, provider errors or rate limits.

DELIVER a table: failure kind → what is recorded → transient or permanent → evidence. Then a decision table: for each current `blocked` path, what the retry policy should do (retry immediately, retry with backoff, block, or ask a human), with the smallest state change that expresses it (no new statuses). Name any failure that MUST NOT be retried automatically (unknown model, no remote, missing test command, review rejection) and why.

WRITE exactly one file: `docs/retry-evidence.md`, sections "what is recorded" (commands + trimmed output), "failure catalogue" (the table), "proposed retry policy" (decision table + a bounded-attempts sketch), "sources" (file:line, command). Badge every claim [measured]/[code]/[schema]/[inference]; invent nothing. Reply with a 10-line summary and the path.

### 2026-11-28 02:30 · assistant

I'll start by loading the relevant skills, then investigate the primary sources.

### 2026-11-28 02:41 · assistant

Now I have all the evidence. Writing the document.

### 2026-11-28 02:44 · assistant

`docs/retry-evidence.md` written (594 lines, one file, nothing else touched — `git status` shows only `?? docs/retry-evidence.md`).

**Summary (10 lines)**

1. The error is **not** in `runs` / `run_attempts` / `provider_turns` — those payloads are status-only; `attempt_ordinal = 1` and `reason = "initial"` for all 1129 attempt rows, so T3's retry is invisible there. `[measured]`
2. It lives in exactly one place: `orchestration_v2_projection_turn_items` rows with `type='error'` (220 of them) carrying `failure{class,message,code,retryable}` and `retry{attempt,maxAttempts,retryDelayMs}`. `[measured]`
3. `failure.retryable=false` does **not** mean "don't retry" — it means pi already retried 3× inside the turn; all 98 terminal timeouts/429s/5xx carry it. `[code]` + `[measured]`
4. `interrupted` (17/20), `cancelled` (2/3), `rolled_back` (2/2) have **no** error item: not provider failures, don't read them as such. `[measured]`
5. `t3 thread show --json` returns `{thread, messages}` where `thread` is `OrchestratorMcpThreadDetail` — **no** `lastError`/`lastErrorClass`/`usageLimitResetAt`; those exist only on `OrchestrationV2ThreadShell`, unreachable from the CLI. No command exposes attempts. `[schema]`
6. So `watcher.py` can see *that* a run failed but never *why* — it reads only `.status` and `.latestRunId` from a payload that already contains more. `[code]`
7. `failure.resetAt` is **never populated** (0/220), so `usage_limit` must block or parse "resets in 10d 8h" — a 3-attempt loop burns out in one minute (6 measured runs, 0.0 min each). `[measured]`
8. The working tree already retries (`RETRY_DEFAULTS`, `retry_or_block`, `dev_attempts`/`test_attempts`, `dev_run_id` → `ready`/`blocked`, no new statuses), so 20 `blocked` sites remain, of which ~9 are plausibly transient. `[code]`
9. Three paths are worse than any `blocked` and are **not** in the retry work: unknown model/preset and no-remote/push-failure raise without blocking (head-of-line and infinite re-try, contradicting `docs/usage.md:135`), and an unreadable `thread show` stalls silently. `[code]`
10. Must-not-retry: unknown model, no remote, empty `test_cmd`, review rejection, `usage_limit`, context overflow, provider version mismatch — plus the constraint that the `note` is not a stable key (the live ticket DB still holds notes in the previous language).

Skills used: `research`.


## Links

- Back to [[t3-workflow Index]]
