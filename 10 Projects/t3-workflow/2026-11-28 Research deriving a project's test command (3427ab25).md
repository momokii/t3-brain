---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ad8f4227f-f8ff-43f3-82f8-aa25345186c6%3Adelegate-task%3A3427ab25-e418-49a2-bb7a-d150774b4a75"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T08:48:17.801Z"
provider: "pi"
created: "2026-11-28T08:42:11.483Z"
updated: "2026-12-05T08:48:20.011Z"
source: "t3"
generated: true
---

# Research: deriving a project's test command

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 08:42 · user

Act as the research sub-agent for this task.

Read-only research in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow. Do not run project test suites, do not start threads, no network.

QUESTION: a ticket queue runs ONE shell command on the host to prove an agent's work (exit code only). The owner wants a sensible default command derived from what the project already declares, instead of typing one per ticket, and wonders whether the command could be generated from the ticket text itself. Investigate primary sources on this machine (files in the owner's project folders under /home/kelanach, plus the tools installed) and answer:

1. For the project folders registered in T3 (`select title, workspace_root from projection_projects where deleted_at is null`, read-only sqlite at ~/.t3/userdata/statev2.sqlite), what test entrypoint does each one actually declare? Check for `Makefile` targets (`check`, `test`), `go.mod`, `package.json` scripts, `pyproject.toml`/`pytest.ini`/`tox.ini`, `Cargo.toml`, `tests/` layout, CI workflow files. Produce a table: project, evidence file+line, the command that would run its suite, and whether that command is likely safe to run unattended (network? docker? mutates data?).
2. Which of these commands are NOT safe as an automatic proof gate (deploy, migrations, network access, interactive prompts, watch mode, writing outside the repo)? Quote the declaration (script target, CI step) that shows it.
3. Is deriving the command from the ticket text trustworthy? Compare with `docs/architecture.md` (test stage runs on the host, exit code only) and `AGENTS.md` invariant 5. State plainly what a model-authored test command could be made to do, and why a project-declared command is the safer default.
4. Check whether the repo's own `make check` is a good example (`Makefile` targets, what it runs), and whether a single detection rule could cover the owner's projects, or whether per-project config is still required.

WRITE exactly one file: `docs/test-command-detection.md`, with "what each project declares" (table), "safety of each command", "detection rules worth implementing" (ordered precedence with the exact file checks), "what must stay explicit", and "sources" (file:line, command). Badge every claim [measured]/[code]/[schema]/[inference]; invent nothing. Do not create or modify any other file. Reply with a 10-line summary and the path.

### 2026-11-28 08:42 · assistant

I'll start by reading the project's docs and querying the T3 project registry.

### 2026-11-28 08:42 · assistant

`sqlite3` CLI isn't installed; I'll use Python's read-only URI.

### 2026-11-28 08:44 · assistant

Detection already exists in-code. Reading it now.

### 2026-11-28 08:47 · assistant

I have enough measured evidence. Writing the single output file.

### 2026-11-28 08:48 · assistant

Done. One file written, nothing else touched (`git status` shows only `?? docs/test-command-detection.md`).

1. Detection already exists in-code: `tickets/project_test.py` reads declarations only, is wired into `board/server.py` (`GET /api/projects`, `POST /api/tickets`) and documented at `docs/api.md:297-301`.
2. Measured across the 12 T3-registered projects: 6 detect a command, 6 return none; the none-set is exactly the bespoke ones (`alarm_automation`, `idmr-alarm-sender`, `petarasa`, `video-maker`, `shirudo-app`, and `$HOME`).
3. Of the 6 detected, only `t3-workflow`'s `make check` is right; `buktirilis` `make check` needs a PostgreSQL that is not listening on 55432; `boxbox-replay` picks host `python3`, which has no pytest (its `.venv` does, 9.2.0); `cve-injector` yields `vitest run --run`; `opencode-dashboard` misses `go build`/`go vet` and its 36 web tests; `brain` picks `make check`, which is only the vault linter.
4. Unsafe-as-gate declarations are quoted: buktirilis `db`/`migrate`/`deploy`/`image-scan`/`dev`, brain `sync`/`export`/`restore-check`, t3-workflow `snapshot`/`dry-run`, cve-injector's Playwright `webServer`, and `hf` → `npx --yes hyperframes@0.9.69`.
5. Ticket-text derivation is rejected on evidence: `shell=True` in the project cwd (`watcher.py:909-911`), exit-code-only with a 40-line tail (`:917-920`), `AGENTS.md:26`, and the detector's own stated rationale at `project_test.py:3-8`.
6. A generated command is authored by the agent being judged, so it can weaken tests, reach `~/.ssh`/`~/.t3`, write outside the repo, or burn the 1800 s budget — all recorded as `[PASS]` if it exits 0.
7. Proposed rules are ordered with exact file checks, adding three missing pieces: an interpreter-availability probe, a `needs_setup` flag for Makefile targets whose recipe mentions docker/alembic/npm ci, and a depth-two `*/tests` rule that would catch `idmr-alarm-sender`.
8. `kelanach` must stay undetected: its `workspace_root` is `/home/kelanach`, and a recursing detector would find every other repo.
9. Per-project config stays required for the nine cases where policy, not a file, decides — the changed recommendation is `brain` → `make test`, `buktirilis` → `make lint typecheck`.
10. Gap worth fixing: the CLI path (`tickets/cli.py:74,131`) never calls the detector; only the board does.

Path: `/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow/docs/test-command-detection.md`

Skills used: none available matched (read-only investigation; no Go/UI/test-suite work was performed).


## Links

- Back to [[t3-workflow Index]]
