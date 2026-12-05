---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Acae3d832-43c2-4366-ac26-45f5a2fe163c%3Adelegate-task%3A5283a73b-c47f-4008-a39a-229b40dda30c"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T14:59:08.362Z"
provider: "pi"
created: "2026-11-28T14:56:40.907Z"
updated: "2026-12-05T14:59:29.258Z"
source: "t3"
generated: true
---

# Standards review: Second Brain feature commit

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 14:56 · user

Act as the review sub-agent for this task.

Read-only Standards review of the committed Second Brain change in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 5fb910e6909206284a7ea0f832cd192245562e70 (the commit before the feature). Current HEAD: cd709b9cc89f3f70c73ed4674ae9b2c85736cb3e. Working tree is clean.
Diff command: `git diff 5fb910e...HEAD` (three-dot).
Commits: `git log 5fb910e..HEAD --oneline` → 65acea4 feat(board): add a read-only Second Brain vault view; cd709b9 fix(board): make the Second Brain label toggle effective.

Read the diff and all changed/new files. Key paths: board/server.py, board/static/brain.js, board/static/index.html, board/static/guide.html, tests/test_board.py, docs/api.md, docs/architecture.md, docs/operations.md, docs/second-brain.md, docs/usage.md, AGENTS.md, README.md, CHANGELOG.md, board/static/vendor/*, screenshots.

Documented standards sources to check: AGENTS.md (invariants, Python 3.12 stdlib-only, no Python deps, tests hermetic, docs English, minimal in-scope edits), README.md, docs/architecture.md, docs/api.md, docs/ops.md (if present; actual docs/operations.md), existing style in board/server.py and board/static/index.html.

Also apply this smell baseline (judgement calls only): Mysterious Name; Duplicated Code; Feature Envy; Data Clumps; Primitive Obsession; Repeated Switches; Shotgun Surgery; Divergent Change; Speculative Generality; Message Chains; Middle Man; Refused Bequest. Repo standards override the baseline; skip tooling-enforced issues.

Report per file/hunk: (a) hard violations of documented standards, cite the rule; (b) baseline smells, name them and quote the hunk; (c) any real correctness/security/a11y/regression risk you can see. Distinguish hard violations from judgement calls. Under 400 words. Do not edit, commit, push, or run destructive commands.

### 2026-11-28 14:56 · assistant

I'll start by reading the documented standards and the diff.

### 2026-11-28 14:59 · assistant

Read the full diff, all changed files, `AGENTS.md`/docs standards, and ran `python3 -m unittest tests.test_board -v` → **71 tests OK** (evidence for the behaviour claims).

## (a) Hard violations
None found. Verified against the documented rules: stdlib-only imports (`shutil`, `threading`, `time`); invariant 8 (token on all three routes, `401` even with no token configured, tested); invariant 11 (`shell=False`, argv, 10 s cache, no `brain put`, path rejection before the CLI); owning docs updated (api/architecture/operations/usage/README + new `second-brain.md`); tests hermetic (fixture vault, fake CLI, temp dirs); vendored Cytoscape actually 3.35.0 with MIT license, overrides unwrapped.

## (b) Judgement calls / baseline smells
- **`docs/usage.md` — scope creep** (AGENTS "one logical change per commit"; global "minimal and in-scope"): the FAQ rewrite `"the card's live modal shows an answer box for the waiting thread"` documents a pre-existing feature, shipped inside `65acea4 feat(board)`. Accurate, just mis-batched.
- **`board/server.py` — Duplicated Code**: the `notes` and `graph` blocks are line-for-line identical (`if not self._brain_authorised(): … refresh = (query.get("refresh") or [""])[0] in ("1","true")`); only the route and `["list"]`/`["graph"]` differ. Also `f"brain {args[0] if args else ''}"` twice in `brain_json`. Mirrors the pre-existing `/api/fs` shape, so not a break with style.
- **`board/static/brain.js` — Duplicated Code** with `index.html`'s inline script: re-implements `api()`, `toast()` (vs `say`), dates (`Intl.DateTimeFormat` appears once in `index.html`, twice more here) and a size formatter.
- **`brain.js renderList` — Mysterious Name**: `retryBtn.hidden = state.loaded;` inside the empty branch, then `retryBtn.hidden = false;` after it; the first assignment is dead.
- **`index.html` CSS**: `.brain-list-pane, .brain-graph-pane` declared three times consecutively (position/max-height/scroll-margin).
- **Three writers of one string**: `updateSummary`, `renderGraph`, `applyGraphFilter` each set `graphSummaryEl` with "…The list is the keyboard-accessible alternative."

## (c) Real risks
1. **Privacy leak via static shots**: unauthenticated `/static/shots/brain.png` and `brain-mobile.png` show live vault data — real project names (`cve-injector`, `idmr-alarm-sender`, `t3-workflow`), real `thread` note titles and counts. Undercuts the invariant-8 rationale this commit adds.
2. **Env leak**: `env = {**os.environ, "BRAIN_VAULT": str(vault)}` hands `T3_BOARD_TOKEN` and everything else to the CLI.
3. `BRAIN_VAULT=""` → `Path(".")`, so any repo `.md` becomes readable on the token route.
4. `?refresh=1` is unthrottled: two subprocess spawns per request, 10 s each.
5. **a11y**: `role="tab"`/`aria-controls="brain-list-pane"` but panes lack `role="tabpanel"` and roving `tabindex`; `aria-selected` points at nothing valid.
6. `obsidian://open?vault=brain` hardcodes the vault name though it is configurable.
7. `board/static/shots/brain-mobile-list.png` (60 KB) is referenced nowhere in html/md/py.


## Links

- Back to [[t3-workflow Index]]
