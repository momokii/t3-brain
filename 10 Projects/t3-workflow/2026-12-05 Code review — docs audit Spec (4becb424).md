---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Aafa265df-8523-4f18-a0b4-4b9e6340cfc0%3Adelegate-task%3A4becb424-823b-4985-8613-b77adf879455"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-05T04:28:17.118Z"
provider: "pi"
created: "2026-12-05T04:20:18.133Z"
updated: "2026-12-12T04:28:38.513Z"
source: "t3"
generated: true
---

# Code review — docs audit Spec

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-05 04:20 · user

Act as the review sub-agent for this task.

Spec-axis review of a documentation/deployment audit commit. Read-only; no subagents.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening
Fixed point: d3b3c40
HEAD: 025d735d6526408ddb547737396ebb838d325be0
Diff: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/documentation-audit-research/review-d3b3c40..025d735.diff

Spec source:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/docs/documentation-audit-research.md
and the user request: ensure docs are latest and represent actual code, including deployment, how it connects to T3, notifications, Second Brain setup/how it works, and E2E; fix gaps.

Report: (a) requirements missing or partial; (b) unrequested behavior/scope creep; (c) claims that look implemented but are wrong. Quote the spec/claim for each finding. Check the new Docker mounts/notifier setup/Dockerfile default/backup-rollback docs against the actual files. Under 350 words.

### 2026-12-05 04:20 · assistant

I'll start by reading the spec, the diff, and the repo state.

### 2026-12-05 04:28 · assistant

**Spec-axis review — d3b3c40..025d735 (HEAD 025d735)**

Verified against files: `python3 -m unittest tests.test_docs tests.test_deploy` → 29 tests OK; `tickets/cli.py backup --offsite` works; `store.py migrate()` is `alter table … add column` only, so "forward-only" is true. (`make test` exceeded 300 s here — no failure observed; unverified.)

**(a) Missing / partial**

1. **G7 is not fixed for the measured case.** Audit fix: "`docs/docker.md:79` use `T3_BOARD_HOST=… deploy/docker/smoke.sh`". Shipped: `T3_BOARD_HOST="${T3_BOARD_HOST:-127.0.0.1}" deploy/docker/smoke.sh`. The shell never reads `.env`, so a compose board bound to the tailnet IP (what the same page tells you to do: "use the Tailscale address") still gets five `FAIL … 000`. The `curl -s http://127.0.0.1:8787/healthz` on the line above still hardcodes loopback. Only the `|| true` / `${code:-000}` part landed.
2. **G4 partial.** No runnable schedule, only "Schedule the backup from the host (cron or a systemd timer)" — no unit/cron line, unlike every other runbook. The block also mixes `docker compose run … board python3 tickets/cli.py backup` with a host-only `python3 tickets/cli.py backup --offsite /mnt/backup` under one comment ("run this on the host if /mnt/backup is not mounted") that reads as qualifying the compose command.

**(b) Scope creep** — none material; `Dockerfile`, `docker-compose.yml`, `smoke.sh`, tests and the README index entries all map to G1/G2/G7/G9.

**(c) Wrong claims**

1. `docs/notifications.md`: "The backup service and timer carry the same alert, so a failed snapshot is visible too." `deploy/t3-backup.timer` has **no** `OnFailure=` (only `Description`, `[Timer]`, `[Install]`); only `t3-backup.service.in:3` does.
2. `docs/docker.md`: "a bare `docker run` stays loopback-only unless you override the command" — understated: without host networking, `docker run -p 8787:8787` is now unreachable at all, the previous default's only use.
3. The audit doc contradicts itself at HEAD: "Seven mounts are exactly the ones listed (`docs/docker.md:36-46`) … accurate" versus G1 "omits both paths from the mount table"; its evidence `Dockerfile:22 CMD … --host 0.0.0.0` is false at HEAD, yet README indexes it as "source-backed audit".
4. Minor stale citation: notifications.md cites `bridge/t3_bridge.py:54-112` for allowlist enforcement; enforcement is at `:485`.

Skills used: `code-review`, `verification-before-completion`.


## Links

- Back to [[t3-workflow Index]]
