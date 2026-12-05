---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A6211c88a-b6d9-48c0-9db2-e31396747bac%3Adelegate-task%3Ac016590c-4e67-48a7-90c0-0acb3d5c6779"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T13:19:44.278Z"
provider: "pi"
created: "2026-11-28T13:15:05.821Z"
updated: "2026-12-05T13:20:26.635Z"
source: "t3"
generated: true
---

# Spec review: Second Brain board

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 13:15 · user

Act as the review sub-agent for this task.

Read-only Spec review of the uncommitted Second Brain board change in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow. Do not edit, commit, or run destructive commands. Inspect `git diff HEAD` plus new files.

Spec sources (read fully):
- /home/kelanach/brain/docs/t3-workflow-brain-ui-handoff.md
- /home/kelanach/brain/docs/t3-workflow-brain-ui-research.md
- /home/kelanach/brain/docs/contract.md
- This task's requirements: (1) nav Board/Second Brain with #brain, keep #list, #live-*, #report-*, dialogs and token working; (2) note list + interactive graph (degree size, pan/zoom, hover highlight, click detail, filters zone/type/project/search, local graph depth 1-2, fit/reset); (3) desktop split, mobile List/Graph tabs, keyboard-accessible list as text alternative; (4) token-guarded read-only /api/brain/notes, /api/brain/graph, /api/brain/note?path= with traversal/symlink rejection, shell=False, timeout + 503; (5) no vault writes, no own wikilink parser, no Python dependency, no board behaviour regressions; (6) tests for auth 401, proxy shape, traversal/symlink, 503, static nav/graph mount, existing tests green; (7) vendored Cytoscape.js 3.35.0 MIT UMD; (8) make check green, UI works at 1440px and 390px, screenshots, `git -C ~/brain status` clean.

Report: (a) requirements missing or partial (quote the spec line); (b) scope creep not asked for; (c) requirements that look implemented but are wrong. Check tests actually prove the claims, not just names. Under 400 words, findings only.

### 2026-11-28 13:15 · assistant

I'll start by inspecting the diff and spec sources.

### 2026-11-28 13:19 · assistant

**(a) Missing / partial**

- Requirement 8 "`git -C ~/brain status` clean" fails now: `M tests/test_api.py` (+16 lines adding `brain list/graph --json` CLI tests, mtime 20:17). Not board code, but the DoD check as stated is unverified/dirty.
- Handoff: "a depth slider changes it" — depth is a two-option `<select>` (`index.html:519`), not a slider. "detail opens as a full-height sheet" — it is a centred `dialog`, `max-height: 92vh` (`index.html:375,410`).
- Handoff "Never let a traceback escape" partially met: timeout 503 works (verified), but no test covers it; `?refresh=1`, `BRAIN_VAULT` env forwarding and the 404-vs-503 split on `note` are untested (the fake CLI ignores env and `--json` placement, so the tests cannot catch a broken invocation).
- Requirement 1 (`#list`, `#live-*`, `#report-*`, dialogs) has no verification: only static markup is asserted. The new `hashchange` handler (`index.html:2402`) omits `#new/#adopt/#projects/#legend`, so those deep links do nothing from `#brain`.
- Mobile screenshot proves only the Graph pane; the 390 px List pane (the required text alternative) is unshown.

**(b) Scope creep**

- Unrelated `docs/usage.md` FAQ rewrite about the live-modal answer box (belongs to the earlier "answer a waiting thread" feature).
- Extras beyond spec: `--brain-vault/--brain-bin` flags (spec asked env + `Handler` attrs), sortable type/project/zone columns (spec: "Sort by title/updated/size"), new `docs/second-brain.md` overlapping `api.md`/`architecture.md` although AGENTS.md assigns endpoints to `docs/api.md`.

**(c) Implemented but wrong**

- **Traceback escapes.** `server.py:193` decodes stdout with `encoding="utf-8"` (strict); a non-UTF-8 byte raises `UnicodeDecodeError`, which is not an `OSError`, so `server.py:198` misses it. Reproduced against a stub emitting `b'\xff\xfe…'`: `brain_json` raises instead of returning `503 {"error": …}`. One corrupt byte in a note's CLI output breaks the route.
- **CHANGELOG duplicated.** The same `## [Unreleased]` Second Brain block is added twice — top of file and again at `CHANGELOG.md:220` (`sed 220-240` matches the block at line 5). Two hunks added identical content.
- **Doc inaccuracy.** `docs/api.md`: "Add `?refresh=1` … to bypass both cache entries" — it bypasses only that route's key.
- Stale sample: `docs/api.md` prints `"stats": {"nodes": 363, "edges": 373}`; live vault is now 365/375.

Verified green: `make check` → 212 tests OK (skipped=2) + 27 OK; vendored file reports 3.35.0 with MIT license; no `innerHTML` in `brain.js`; screenshots are 1440×900 and 390×844.


## Links

- Back to [[t3-workflow Index]]
