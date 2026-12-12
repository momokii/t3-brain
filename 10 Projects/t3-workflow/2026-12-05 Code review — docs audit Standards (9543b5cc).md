---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Aafa265df-8523-4f18-a0b4-4b9e6340cfc0%3Adelegate-task%3A9543b5cc-ff54-4962-8071-246879699b6c"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-05T04:30:58.670Z"
provider: "pi"
created: "2026-12-05T04:20:18.527Z"
updated: "2026-12-12T04:31:38.558Z"
source: "t3"
generated: true
---

# Code review — docs audit Standards

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-05 04:20 · user

Act as the review sub-agent for this task.

Standards-axis review of a documentation/deployment audit commit. Read-only; no subagents.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening
Fixed point: d3b3c40
HEAD: 025d735d6526408ddb547737396ebb838d325be0
Diff: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/documentation-audit-research/review-d3b3c40..025d735.diff

Standards sources: AGENTS.md (docs ownership, invariants, environment), README.md, docs/installation.md, docs/operations.md, docs/docker.md, docs/notifications.md, docs/second-brain.md, tests/test_docs.py, tests/test_deploy.py.
Smell baseline: Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest. Repo standards override baseline; baseline smells are judgement calls.

Report per file/hunk: (a) documented standard violations with citation; (b) baseline smells with hunk quote; distinguish hard violations from judgement calls. Check the new docs/config claims against actual code/config where visible. Under 350 words.

### 2026-12-05 04:20 · assistant

I'll start by reading the diff and standards sources.

### 2026-12-05 04:30 · assistant

**Verification:** `make check` exit 0 — 316 tests + 27 (bridge) OK. Read: Dockerfile, docker-compose.yml, deploy/*.in, board/server.py, tickets/{store,backup,cli}.py, bridge/t3_bridge.py, all touched docs/tests.

## Hard violations

**`docs/notifications.md`** — evidence citation is wrong. `"it accepts only chat ids in telegram.allowChatIds (bridge/t3_bridge.py:54-112 ...)"`: 54-112 is `STATE_DIR`/`audit()`/`load_config()`; the allowlist check is `bridge/t3_bridge.py:485` (and `:569`). Same paragraph cites `:95-108` for the fallback, which actually starts at `:104`. Claim true, citation false — the whole point of this commit is source-backed claims.

**`docs/docker.md`** Verify hunk — the advertised fix is a no-op:
`T3_BOARD_HOST="${T3_BOARD_HOST:-127.0.0.1}" deploy/docker/smoke.sh  # core reads + token enforcement`
`deploy/docker/smoke.sh:7` already defaults `HOST=${T3_BOARD_HOST:-127.0.0.1}`, and `.env` is never exported, so G7's tailnet failure (`FAIL … 000000` on a tailnet bind) still reproduces verbatim.

**`docs/operations.md`** Environment table — `"Put board variables in board.env, not in a shell profile, so the systemd unit sees them."` Only `deploy/t3-board.service.in:8` has `EnvironmentFile`. Rows `T3_TICKETS_DB | store/CLI`, `T3_WORKFLOW_CONFIG | store/CLI` can therefore be honoured by the board and ignored by the watcher/bridge that read the same module — a split-state trap the table's module-level "Read by" column hides, and `tests/test_docs.py` does not cover.

**`docs/operations.md`** `T3_BACKUPS_DIR | board metrics | where /metrics looks` — `/healthz` and `POST /healthz` also use `self._backup_dir()` (`board/server.py:841,1277`). Understated.

## Judgement calls

- **Duplicated Code** — the notifier block appears twice verbatim (installation.md §8 and notifications.md); neither copy is test-asserted, so drift survives `make check`. Contradicts AGENTS.md's single-owner rule ("procedures → `docs/operations.md`").
- **Duplicated Code (in-file)** — notifications.md bullet 2 `"**failure-alert notifier**: ~/.config/t3-wa-notify/config.json"` then bullet 4 `"fallback credentials: ~/.config/t3-wa-notify/config.json"`.
- **Primitive Obsession** — `tests/test_deploy.py`: `assertIn('--host", "127.0.0.1"', dockerfile)` couples to JSON spacing; a one-line CMD breaks it for no behaviour change.
- **Speculative defence** — `code=${code:-000}` after `|| true`; `curl -w` always emits a code.
- **test_docs brittleness** — new test locks prose (`"does **not** run systemd `OnFailure`"`, `"Backup, alerts and rollback"`) across five files; nothing asserts docker.md's mount table matches compose (G9's real ask).

Good: Dockerfile loopback default now matches README:131; compose/table mount counts match 9↔9; architecture's `query_only` wording verified.


## Links

- Back to [[t3-workflow Index]]
