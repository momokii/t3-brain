---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Aafa265df-8523-4f18-a0b4-4b9e6340cfc0%3Adelegate-task%3A36bdb3d7-f9fc-4726-b0f5-f6dfc85e211f"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-05T04:11:22.212Z"
provider: "pi"
created: "2026-12-05T04:04:09.946Z"
updated: "2026-12-12T04:11:38.306Z"
source: "t3"
generated: true
---

# Documentation audit research

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-05 04:04 · user

Act as the research sub-agent for this task.

Documentation audit research for t3-workflow. Read-only; do not edit code/docs except the one note file below.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow
Focus: verify that the public docs represent the actual code and are end-to-end usable, specifically:
- deployment: systemd units/installer, Docker compose/image, paths/mounts, backup, upgrade/rollback;
- how it connects to T3 Code (CLI, statev2.sqlite read-only, projects/threads, model catalogue);
- notifications: Telegram bridge commands/approvals/reports, systemd OnFailure alert, Docker behavior;
- Second Brain setup and operation: brain CLI/vault, board env, routes, token, caching, Docker mounts, verification;
- E2E/setup claims and version claims.

Read primary sources: README.md, docs/installation.md, docs/agent-setup.md, docs/architecture.md, docs/operations.md, docs/docker.md, docs/second-brain.md, docs/security.md, docs/usage.md, docker-compose.yml, Dockerfile, deploy/, bridge/t3_bridge.py, scripts/alert.py, board/server.py, tests/test_docs.py, and the live `t3 --version`/Python version. Do not rely on secondary summaries.

Write ONE Markdown note: `docs/documentation-audit-research.md` (English). Include:
1. a claim-by-claim table: doc claim, source file:line (code/config) or measured command, verdict (accurate / stale / missing / overclaimed);
2. concrete gaps with severity (Critical/Important/Minor) and the smallest doc/config fix;
3. a short “is it E2E documented?” verdict, including what cannot be tested on this machine;
4. Sources section with repo paths and exact external/primary URLs only where used.

Keep under ~180 lines. Do not change other files. Return only: status, path, top 5 gaps.

### 2026-12-05 04:04 · assistant

I'll start by reading the primary sources.

### 2026-12-05 04:11 · assistant

**Status:** complete (read-only audit; only `docs/documentation-audit-research.md` created, 189 lines)

**Path:** `docs/documentation-audit-research.md`

**Top 5 gaps:**
1. **Critical — Docker bridge cannot see its config/state.** `docker-compose.yml:22-29` mounts neither `~/.config/t3-bridge` nor `~/.local/state/t3-bridge`, yet `bridge/t3_bridge.py:53-57` reads both. The container silently falls back to the notifier token, ignores `bridge.allowWrites`/`t3.*`, and loses audit + `state.json` on `docker compose down`. `docs/docker.md:36-46` omits both from the mount table.
2. **Important — image binds `0.0.0.0`.** `Dockerfile:22` `CMD … --host 0.0.0.0` contradicts the "never 0.0.0.0" rule in README/installation/security/agent-setup; compose hides it, `docker run` does not.
3. **Important — `alert.py` has no install step.** `scripts/alert.py:22-30` needs `~/.config/t3-wa-notify/config.json` with `{telegram:{botToken,chatId}}`; docs only name the path, never create it or show the schema — the live host has a `t3-alert@…` unit sitting `failed`.
4. **Important — Docker has no backup, crash alert or rollback.** Backup is presented as `t3-backup.timer` only; compose has no timer, `restart: unless-stopped` replaces `OnFailure=`, and the mutable `t3-workflow:local` tag leaves no documented way back.
5. **Important — "the units read `board.env`" is wrong.** `docs/installation.md:226` vs `deploy/t3-board.service.in:8`: only the board unit does; the bridge has no `EnvironmentFile`, so `T3_BRIDGE_CONFIG` can't be set from a unit.

(`make check` exits 0; `systemd-analyze verify` passes on all rendered units; restore drill, `/healthz`, token 401s and the 459 == 459 brain count were reproduced live. Everything else was not executed and is marked as such.)


## Links

- Back to [[t3-workflow Index]]
