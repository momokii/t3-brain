---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A91161324-ddf5-4223-8dd6-2a60f8791336%3Adelegate-task%3A87f80d8e-96a4-4ba8-b468-39df79d3c574"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-29T01:09:31.060Z"
provider: "pi"
created: "2026-11-29T01:06:10.576Z"
updated: "2026-12-06T01:09:43.566Z"
source: "t3"
generated: true
---

# Standards review: public release

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-29 01:06 · user

Act as the review sub-agent for this task.

Read-only Standards review of the full public-release change in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 5fb910e6909206284a7ea0f832cd192245562e70. Current HEAD: dadb043d9773f42358f000770e453e859ae788e4. Working tree clean.
Diff: `git diff 5fb910e...HEAD` (three-dot).
Commits: `git log 5fb910e..HEAD --oneline` → 65acea4, cd709b9, f7e491d, dadb043.
Read all changed/new code, tests, config templates and docs. Key paths: board/server.py, board/static/brain.js, board/static/index.html, board/static/guide.html, tests/test_board.py, tests/test_config_example.py, docs/installation.md, docs/agent-setup.md, docs/second-brain.md, docs/docker.md, docs/operations.md, docs/api.md, README.md, config.example.json, bridge/config.example.json, deploy/docker/.env.example, board/static/vendor/*, screenshots.

Documented standards to check: AGENTS.md invariants/environment; README; docs/architecture.md, docs/api.md, docs/operations.md; test hermeticity; Python 3.12 stdlib-only; no secrets in repo; public docs must be accurate and not contain owner-specific paths; install instructions must be executable and agent-able.

Apply this smell baseline (judgement calls only): Mysterious Name; Duplicated Code; Feature Envy; Data Clumps; Primitive Obsession; Repeated Switches; Shotgun Surgery; Divergent Change; Speculative Generality; Message Chains; Middle Man; Refused Bequest. Repo standards override the baseline; skip tooling-enforced issues.

Report per file/hunk: (a) hard violations of documented standards, cite the rule; (b) baseline smells; (c) concrete correctness/security/a11y/regression/documentation defects. Verify claims where practical (tests, curl, local links, shell syntax) but do not edit/commit/push. Under 400 words. Findings only.

### 2026-11-29 01:06 · assistant

I'll start by examining the repo structure and the diff.

### 2026-11-29 01:09 · assistant

## Standards review — `5fb910e...dadb043` (read-only)

**Verified:** `make check` passes (board/tickets/watcher + 27 bridge tests); all relative doc links resolve; `vendor/cytoscape.min.js` is 3.35.0 with MIT header + `cytoscape.LICENSE`; `.env` is gitignored/untracked; brain routes need the token, run `shell=False`, and reject traversal/symlink/non-`.md` (tests + `brain/server.py` read).

### Hard violations

- **AGENTS.md › Git › "one logical change per commit"** — `dadb043` bundles install/agent-setup/second-brain docs with an unrelated `docs/usage.md` FAQ behaviour edit ("answer box … returns to `ready`") and the `bridge/config.example.json` path change. Divergent change inside one commit.
- **Owner-specific paths in the public repo** — `HANDOFF.md:173,192` (tracked) contain `/home/kelanach/Public/main-linux-kelanach/...`; `board/static/index.html:611,654` still ship `/home/kelanach/...` placeholders (pre-existing, but a public UI defect). `HANDOFF.md`/`REVIEW.md` remain tracked alongside the release.
- **Docs must match code** — `docs/operations.md:79`, `CHANGELOG.md` say the CLI gets "`PATH`, `HOME`, locale and `BRAIN_VAULT`"; `brain_json()` also forwards `TZ`, `PYTHONUTF8`, `PYTHONIOENCODING`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`.

### Baseline smells

- **Duplicated Code** — `board/server.py` `/api/brain/notes|graph|note` blocks repeat token check → `parse_qs` → `refresh` parsing → `_json` three times; one `_brain_route()` would remove ~25 lines.
- **Speculative Generality** — `config.example.json` ships `watcher.worker`; nothing reads it (`--worker` is a CLI arg only).
- **Divergent Change** — `tests/test_config_example.py::test_the_public_installation_pages_exist_and_name_t3` asserts doc length/prose, not config; brittle and misplaced.

### Defects

- `docs/installation.md` §5 ends with `kill %1`: job control fails in the non-interactive shells agents use; `agent-setup.md` correctly uses `$BOARD_PID`.
- `docs/operations.md:71` `TOKEN=$(grep -o '[0-9a-f]\{32\}')` silently truncates any token longer than 32 hex → misleading `401`.
- CLI contract mismatch: `docs/second-brain.md` documents `brain get '<path>.md' --json`; the board runs `brain get --json -- <path>`. No test pins that argv, so a contract-following CLI can 503.
- `brain.js` derives **Outlinks/Backlinks** from `edge.source/target` while new `docs/api.md` says "Edges are undirected for display"; `graphElements()` dedupes directionally, so reciprocal links render twice. Untested.
- `docs/second-brain.md` claims `.` segments are rejected; `pathlib` collapses interior `.` before validation (no security impact, doc over-claims).
- `docs/docker.md` still claims `deploy/docker/smoke.sh` covers "every read endpoint + token enforcement"; smoke.sh has no `/api/brain/*` case, so a broken seam passes.
- `BRAIN_*` is appended with `>>` in three docs unconditionally; repeated runs duplicate keys (unlike the idempotent token block).
- `README.md` illustrative config sets `release.enabled: true` while the template is `false` and the text says enable only with a remote.
- a11y: `#brain` route change moves no focus to the new `h1` and announces nothing (silent SPA navigation).

Skills used: `code-review`.


## Links

- Back to [[t3-workflow Index]]
