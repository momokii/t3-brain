---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A6211c88a-b6d9-48c0-9db2-e31396747bac%3Adelegate-task%3A26b86a2c-d304-4b35-abf0-5e4ef8ed52bb"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T13:16:55.317Z"
provider: "pi"
created: "2026-11-28T13:15:05.753Z"
updated: "2026-12-05T13:17:26.544Z"
source: "t3"
generated: true
---

# Standards review: Second Brain board

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 13:15 · user

Act as the review sub-agent for this task.

Read-only Standards review of the uncommitted Second Brain board change in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow. Do not edit, commit, or run destructive commands. Inspect `git diff HEAD` plus the new files `board/static/brain.js`, `docs/second-brain.md`, `tests/test_board.py` additions, and `board/static/vendor/`.

Standards sources: AGENTS.md (repo invariants, Python 3.12 stdlib only, tests hermetic, docs English), README.md, docs/architecture.md, docs/api.md, docs/usage.md, and existing code style in board/server.py and board/static/index.html.

Report per file/hunk: (a) hard violations of documented repo standards, citing the rule; (b) judgement-call code smells from this baseline: Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest. Skip anything tooling already enforces. Prioritise security, correctness, accessibility, and regressions in existing board behaviour. Under 400 words, findings only.

### 2026-11-28 13:15 · assistant

I'll start by inspecting the repo state and standards sources.

### 2026-11-28 13:16 · assistant

Read-only review; no edits made. `python3 -m unittest tests.test_board` → 68 tests OK.

**README.md / board/static/vendor/ (hard)**
- AGENTS.md Environment: "Python 3.12, standard library only. Do not add third-party dependencies." README's Security model still asserts "**No third-party dependencies**: the attack surface is the standard library plus the T3 CLI" — left untouched by a diff that adds 442 KB `cytoscape.min.js`. Either grant an explicit exception in README + AGENTS.md, or drop the library.

**CHANGELOG.md (hard)**
- `## [Unreleased]` is inserted twice (top and again above `[0.1.1]`). Breaks the Keep-a-Changelog structure the file declares; entries are verbatim duplicates.

**docs/operations.md (hard, doc ownership)**
- AGENTS.md: "procedures → `docs/operations.md`". `BRAIN_VAULT`, `BRAIN_BIN`, `--brain-vault/--brain-bin`, execute-permission on the CLI and read access to `~/brain` are all operator-facing and undocumented there.

**board/server.py**
- Security/doc contradiction: `_authorised()` returns True when `Handler.token == ""`, so with no token configured all three `/api/brain/*` routes are open — against AGENTS.md invariant 11 ("Every `/api/brain/*` route needs the token") and `docs/api.md` ("because note bodies are private").
- Concurrency: `_BRAIN_CACHE` is a module global mutated by `ThreadingHTTPServer` threads with no lock; `now` is captured before the subprocess, so a slow CLI stores an already-stale timestamp; keys are unbounded per resolved vault.
- Duplicated Code / Repeated Switches: the three route blocks repeat token check + `parse_qs` + `refresh` parse; a `path → (args, cacheable)` table removes the third copy.
- Primitive Obsession / Mysterious Name: `brain_available() → (bool, str)`, `brain_json() → (int, object)`, `(float, dict|list)` cache value — error-as-sentinel tuples.
- Info disclosure: the 503 body includes the absolute `BRAIN_BIN`, contradicting `docs/second-brain.md` ("the local absolute path is never sent to the browser").

**board/static/brain.js**
- Correctness: `obsidian://open?vault=brain` hardcodes the vault name — wrong under the documented `--brain-vault`/`BRAIN_VAULT` override.
- a11y: `#brain-graph` is `role="img"` but interactive (click opens notes); tablist buttons (`role="tab"`) have no arrow-key handling and panels lack `role="tabpanel"`; `tr:focus-visible` styles non-focusable rows (dead CSS); `#brain-status` and `#toast` both announce the same failure.
- Speculative Generality: `state.loadingGraph` is assigned, never read.
- Duplicated Code: `api()`, `toast()`, `displayZone()`, `formatDate*`, token read duplicate `index.html`'s inline script.

**board/static/index.html**
- Repeated Switches: the new `hashchange` listener re-implements load-time `#list`/`#report-`/`#live-` routing; extract one handler.
- Regression: `/api/tickets` still polls every 15 s on `#brain` (hiding is CSS-only), contradicting `docs/second-brain.md` "Neither view polls."

**tests/test_board.py**
- `brain_bin` is mutated in two tests and never restored, relying on `setUp`; add teardown. `assertNotIn("innerHTML", js)` is a brittle whitebox check. Hermeticity is fine.

Skills used: none applicable (Python stdlib + repo docs review).


## Links

- Back to [[t3-workflow Index]]
