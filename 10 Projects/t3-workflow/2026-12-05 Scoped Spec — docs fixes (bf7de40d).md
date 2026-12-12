---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Aafa265df-8523-4f18-a0b4-4b9e6340cfc0%3Adelegate-task%3Abf7de40d-d868-48b0-89e3-cfb6e4bce423"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-05T04:40:02.722Z"
provider: "pi"
created: "2026-12-05T04:39:06.917Z"
updated: "2026-12-12T04:40:38.684Z"
source: "t3"
generated: true
---

# Scoped Spec — docs fixes

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-05 04:39 · user

Act as the review sub-agent for this task.

Scoped Spec re-review of documentation audit fixes. Read-only; no subagents.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening
Fix base: 025d735
Head: 4d610031bc0fa5d8b459d6b7cc7e0edff8deaeda
Diff: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/documentation-audit-research/review-025d735..4d61003.diff

Spec: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/docs/documentation-audit-research.md and the user's request to make docs represent actual code, deployment, T3, notifications, Second Brain, E2E.
Original findings: G7 smoke host still no-op; G4 no runnable backup; notification backup timer claim wrong; Docker bare-run caveat; audit note stale contradictions; citation allowlist wrong.
Verify each addressed against actual code/config, and no wrong claim remains. Cite file:line. Under 250 words. Do not re-run full suite.

### 2026-12-05 04:39 · assistant

I'll start by reading the diff and spec to understand what was claimed.

### 2026-12-05 04:39 · assistant

The spec claims G7/G4/notifications/Docker/audit-note/citations are all "Fixed". Let me verify against the actual diff and code.

### 2026-12-05 04:39 · assistant

Now verifying against actual code. Key suspicion: `smoke.sh` itself wasn't in the changed-files list.

### 2026-12-05 04:39 · assistant

G7 and the timer claim verify clean. Now the audit note's internal consistency and the citation allowlist.

### 2026-12-05 04:39 · assistant

Let me confirm the G4 backup path is genuinely writable in the container, and the `.env` keys the new doc snippet reads actually exist.

### 2026-12-05 04:39 · assistant

## Verdict: 5 of 6 addressed; audit note still self-contradicts (blocks)

**G7 smoke host — fixed.** `deploy/docker/smoke.sh:8-9` honours `T3_BOARD_HOST`/`T3_BOARD_PORT`; `smoke.sh:16-17` guards the `000000` (`|| true`, `code=${code:-000}`). `docs/docker.md:84-87` now derives both from `.env` (keys exist: `deploy/docker/.env.example:6-7`). Correct.

**G4 runnable backup — fixed.** `docs/docker.md:173-182` gives `docker compose run --rm --no-deps board python3 tickets/cli.py backup` plus a host cron line; `${HOME}/.local/state/t3-workflow` is mounted rw (`docker-compose.yml:25`), so snapshots reach the host, and `--offsite` is real (`tickets/cli.py:175`). Correct.

**Notification backup timer claim — fixed.** `docs/notifications.md:61` now says only the service carries the alert. Verified: `deploy/t3-backup.service.in:3` has `OnFailure`; `deploy/t3-backup.timer:1-10` has none. Correct.

**Docker bare-run caveat — fixed.** `docs/docker.md:61-62` states a bare `docker run` with the default command is loopback-only; `Dockerfile:22` is `--host 127.0.0.1`. Correct.

**Citation allowlist — fixed.** `docs/operations.md:83-86` matches `board/server.py:256-260` exactly (`PATH`, `HOME`, `LANG`/`LC_ALL`/`TZ`, `PYTHONUTF8`/`PYTHONIOENCODING`, `XDG_CONFIG_HOME`/`XDG_CACHE_HOME`, `BRAIN_VAULT`). Bridge citations `docs/notifications.md:11` → `t3_bridge.py:485`, `:569` resolve. Correct.

**Stale contradictions — NOT fixed.** The note half-updates: G3/G7/G8 headers say "Fixed" while verdict cells still read `missing` (`docs/documentation-audit-research.md:55`) and `accurate, brittle` (`:32`), and `:71` still says no doc names `T3_BRIDGE_CONFIG` — `docs/operations.md:95` now does. Worse, `:158` still answers the headline question "**two seams missing; no for Docker**" and `:166-169` still call G1–G4 seams that "never wire to an artifact", directly contradicting the row at `:29` ("Docker hosts … fixed"). Since §3 is the document's conclusion, this misstates shipped state.

**Fix:** rewrite `:158-169` and the three verdict cells to present tense, or mark them explicitly as the pre-fix record.


## Links

- Back to [[t3-workflow Index]]
