---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Aafa265df-8523-4f18-a0b4-4b9e6340cfc0%3Adelegate-task%3A6a7622da-54b4-4135-8a90-f366dddba01c"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-05T04:41:23.295Z"
provider: "pi"
created: "2026-12-05T04:39:06.831Z"
updated: "2026-12-12T04:41:38.706Z"
source: "t3"
generated: true
---

# Scoped Standards — docs fixes

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-05 04:39 · user

Act as the review sub-agent for this task.

Scoped Standards re-review of documentation audit fixes. Read-only; no subagents.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening
Fix base: 025d735
Head: 4d610031bc0fa5d8b459d6b7cc7e0edff8deaeda
Diff: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/documentation-audit-research/review-025d735..4d61003.diff

Original findings: wrong notification citations, no-op smoke host command, environment-table split-state wording, T3_BACKUPS_DIR scope, duplicate notifier block, brittle Dockerfile test, stale audit note contradictions, Docker bare-run caveat, backup timer alert sentence, Docker backup schedule/rollback.
Verify each is addressed and no new issue introduced. Cite file:line. Under 250 words. Do not re-run full suite.

### 2026-12-05 04:39 · assistant

I'll start by reading the diff and the original findings context.

### 2026-12-05 04:41 · assistant

## Verdict: 7 fixed, 3 partial. No code regressions.

1. **Notification citations — fixed.** `docs/notifications.md:11` cites `t3_bridge.py:485`, `:569` (both real allowlist sites); `:565-589`, `:644-700`, `:88-93` land on `notify_approvals`/`notify_ticket_states`/`audit`.
2. **Smoke host command — fixed.** `docs/docker.md:84-86` derives host+port from `.env`, matching `deploy/docker/smoke.sh:8-9`. Nit: the `sed` doesn't strip quotes, so a quoted `.env` value silently diverges from what compose binds.
3. **Split-state wording — partial.** `docs/operations.md:6-8` scopes `board.env` to board-only vars, but the table (`:100-101`) still marks `T3_TICKETS_DB`/`T3_WORKFLOW_CONFIG` as "store/CLI" while `tickets/store.py:30` resolves them for board, watcher and CLI alike — setting one only in `board.env` still splits the database, and that is unmentioned.
4. **`T3_BACKUPS_DIR` — fixed.** `operations.md:105` matches `_backup_dir()`, which feeds the single snapshot behind `/healthz` and `/metrics` (`board/server.py:594-597`, `:444`).
5. **Duplicate notifier — fixed** (`installation.md:277-279` links the schema; anchor matches `notifications.md:49`). New nit: `notifications.md:17-19` states the fallback twice inside one bullet, then again at `:26-27`.
6. **Dockerfile test — fixed.** `tests/test_deploy.py:55-56` regex matches `Dockerfile:22` and tolerates whitespace.
7. **Audit note — partial.** `documentation-audit-research.md:158` still says "no for Docker"; G9's body (`:150-153`) still claims the tests check neither compose mounts, the Dockerfile host nor the notifier, which `test_deploy.py:58-62` and `test_docs.py:86` now do; `:136` retains the stale `installation.md:270` citation (text sits at `:274`).
8. **Bare-run caveat — fixed** (`docker.md:61-63`).
9. **Timer alert — fixed** (`notifications.md:60`; `deploy/t3-backup.service.in:3` carries it, the timer has none).
10. **Backup/rollback — fixed** (`docker.md:184-188`, `:193`); dropping `--keep 7` is harmless (`tickets/cli.py:174` defaults to 7).

Skills: none loaded (scoped standards re-check; `code-review` not re-run).


## Links

- Back to [[t3-workflow Index]]
