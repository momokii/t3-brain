---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A91161324-ddf5-4223-8dd6-2a60f8791336%3Adelegate-task%3A97f9b463-bf2a-40ef-8cb5-07ff0a6c7e23"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-29T01:10:02.573Z"
provider: "pi"
created: "2026-11-29T01:06:10.666Z"
updated: "2026-12-06T01:10:43.607Z"
source: "t3"
generated: true
---

# Spec review: public release

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-29 01:06 · user

Act as the review sub-agent for this task.

Read-only Spec review of the full public-release change in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 5fb910e6909206284a7ea0f832cd192245562e70. Current HEAD: dadb043d9773f42358f000770e453e859ae788e4. Working tree clean.
Diff: `git diff 5fb910e...HEAD` (three-dot).
Commits: 65acea4, cd709b9, f7e491d, dadb043.

Spec sources (read fully):
- /home/kelanach/brain/docs/t3-workflow-brain-ui-handoff.md
- /home/kelanach/brain/docs/t3-workflow-brain-ui-research.md
- /home/kelanach/brain/docs/contract.md
- Latest user requirements: the repo is going public; installation HOW-TO must be proper end-to-end; T3 Code is a prerequisite because this is an extension of T3; the optional brain/Obsidian feature must document the required vault/CLI structure and how to activate it; setup must be agent-able; previous code-review findings should be fixed; no regressions, proper E2E.
- Existing docs already reviewed for the Second Brain feature: docs/installation.md, docs/agent-setup.md, docs/second-brain.md, config.example.json, README.md, docs/docker.md.

Report: (a) spec requirements missing/partial (quote the spec line); (b) scope creep; (c) requirements that look implemented but are actually wrong; (d) documentation claims that are unverified, unsafe, or not executable; (e) whether the public install path is genuinely end-to-end and agent-able. Check tests against claims. Do not edit/commit/push. Under 400 words. Findings only.

### 2026-11-29 01:06 · assistant

I'll start by reading the spec sources and examining the diff.

### 2026-11-29 01:09 · assistant

## (a) Missing / partial
- Handoff tests §6 requires "`index.html` contains the nav entries, `#brain` route, list and graph mounts, and the graph library script; no note body is inserted with `innerHTML`." `tests/test_board.py::test_brain_page_mounts_nav_list_graph_and_vendored_library` asserts only `href="#brain"`; it never checks `aria-label="Sections"`, the Board entry, or injection in `index.html` (only `brain.js`).
- "proper E2E" is unproven: nothing executes installation.md. `tests/test_config_example.py` only asserts doc length and substrings (`t3.codes/install.sh`, `## Setup`).

## (b) Scope creep
- `tests/test_config_example.py` asserts documentation prose, not behaviour; any legitimate rewording breaks the suite.
- README:179 and usage.md:228 rename the working `fast` example to `agent`, but `config.example.json` defines no `agent` preset.

## (c) Implemented but wrong
- `brain.js:163-172` derives orphans from `state.graph` degrees. When `/api/brain/graph` returns 503 — the case CHANGELOG claims "leaves the list usable" — every note has degree 0, so "hide orphans" hides all notes and "only orphans" shows all.
- CHANGELOG/operations.md: "Only `PATH`, `HOME`, locale and `BRAIN_VAULT` are forwarded". `brain_json()` also forwards `TZ`, `PYTHONUTF8`, `PYTHONIOENCODING`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`. The security claim overstates what is dropped.

## (d) Claims unverified / not executable
- README:194: "Add one from the board's harness/model picker or `GET /api/catalog` before using `--profile agent`." Neither writes `models` into config. Verified: `tickets/cli.py add … --profile agent` → `rejected: model profile 'agent' is not in config (available: none)`.
- installation.md:290, second-brain.md:83, docker.md:130 embed literal `/home/you/brain` inside runnable blocks without a `CHANGE_ME` marker; copy-paste yields an unreadable vault and a 503.
- Verified accurate: `t3.codes/install.sh`, `t3 status`, `t3 project add --title`, v0.1.9, and `brain get --json -- <path>` (argparse accepts the added `--`).

## (e) End-to-end / agent-able
- installation.md §6 ("Without Tailscale: keep `BOARD_HOST=127.0.0.1`") and agent-setup Phase 4 ("Otherwise use `127.0.0.1`") never assign it, then run `deploy/install.sh --host "$BOARD_HOST"`. Verified render with an empty value: `ExecStart=… --host  --port 8787`; the next `curl http://$BOARD_HOST:8787/healthz` becomes `http://:8787`. The documented non-Tailscale install cannot succeed.
- agent-setup Phase 6 PASS gate runs bare `brain list --json`, but the clone exists only at `$HOME/brain/bin/brain`, not on PATH.
- installation.md §5 uses `kill %1`; job control is unavailable to an agent's `sh -c` (`$BOARD_PID` in agent-setup is correct).
- `make check` passes; brain tests do prove 401/shape/traversal/symlink/404/503/timeout/cache, and screenshots match 1440×900 / 390×844.


## Links

- Back to [[t3-workflow Index]]
