---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A0a3875f3-b7d8-4b2a-a2ab-20acd7db9556%3Adelegate-task%3A8ab2a085-79d7-490b-ba8d-d29a92208a72"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T06:53:53.039Z"
provider: "pi"
created: "2026-11-28T06:52:41.751Z"
updated: "2026-12-05T06:54:17.244Z"
source: "t3"
generated: true
---

# Review: standards for the board reading features

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 06:52 · user

Act as the review sub-agent for this task.

Standards review of the repository /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: commit f9ab73f. Diff: `git diff f9ab73f...HEAD` (three-dot). Commits: `git log f9ab73f..HEAD --oneline` (one commit: 4b9eb6d "feat(board): read reports, threads and folders inside the board").

Read-only review. Do not edit, commit or push anything. Report back in the chat only.

Documented standards in this repo: AGENTS.md (invariants 1-11 and environment rules: Python 3.12 stdlib only, tests hermetic, no network/real Telegram/real T3 in tests, board binds tailnet, docs in English), docs/architecture.md (ownership, data model, stages), docs/usage.md, docs/api.md. The repo overrides the baseline below.

Baseline smells (judgement calls, never hard violations): Mysterious Name; Duplicated Code; Feature Envy; Data Clumps; Primitive Obsession; Repeated Switches; Shotgun Surgery; Divergent Change; Speculative Generality; Message Chains; Middle Man; Refused Bequest.

Brief: report, per file/hunk where relevant, (a) every place the diff violates a documented standard, citing the file and rule; (b) any baseline smell you spot, naming it and quoting the hunk. Distinguish hard violations from judgement calls; documented breaches may be hard, baseline smells are always judgement calls. Skip anything tooling enforces. Under 400 words. End with a one-line count and the worst finding in this axis.

### 2026-11-28 06:52 · assistant

I'll start by examining the repo standards and the diff.

### 2026-11-28 06:53 · assistant

## Standards review — `f9ab73f...HEAD` (4b9eb6d)

### Hard violations (documented standard)

1. **`GET /api/fs` is undocumented.** `board/server.py:182–225` adds a route, but `docs/api.md` is not touched — its route table (lines 7–21) and its own rule "`GET` is open to anyone on the tailnet, every `POST` requires the token" are now false. AGENTS.md: "When behaviour changes, update the document that owns it in the same commit: … endpoints → `docs/api.md`."

2. **AGENTS.md invariant 8 vs. the new route.** "`GET` is open to the tailnet, which is the real boundary." `/api/fs` instead gates a `GET` behind `_authorised()`. Stricter, but the invariant text and `docs/api.md`'s auth paragraph now describe a board that no longer exists; one of the two must change. Related risk: when `--token` is set with `inject_token=False`, `TOKEN` is `''` in `index.html:343`, so the picker always 401s with no way to recover.

3. **Docs overclaim the prefix.** `docs/usage.md:147` and CHANGELOG say "**Every** ticket-driven message starts with `🤖 ticket automation`", but `bridge/t3_bridge.py:693` still sends `send_document(..., f"{ticket['id']} report")` — the `done` report caption has no prefix. Either prefix it or drop "Every" (invariant 6: reports are evidence; usage.md owns this claim).

### Judgement calls (baseline smells)

- **Divergent Change / long method** — `board/server.py:182`: a 46-line block inlined in `do_GET`, while every sibling route is 2–4 lines delegating (`/api/catalog` → `load_catalog_cached`). Quote: `"if path == \"/api/fs\":\n    # A folder picker for the board…"` with four inline `self._json(400/403/404…)` escapes. Extract `fs_listing(raw) -> (status, payload)`.
- **Primitive Obsession / Data Clumps** — `index.html`: three module-level mutables `fsTarget`, `fsMode`, `fsCurrent`, plus `data-browse="ticket:attachment_path"` decoded by `.split(':')` and `scope === 'ticket' ? … : …`. One `picker` object, or resolve the input at click time.
- **Speculative Generality / dead code** — `.md blockquote { … }` styling is added but `renderMarkdown` never emits `<blockquote>`; line/table/hr branches give a hand-rolled renderer ~55 lines for a fixed generator.
- **Mysterious Name** — `fsOffer`, `fsUse`, `AUTOMATION` (a prefix string, not an automation) defined at `t3_bridge.py:596`, *after* its first use at 586 and between two functions.
- **Test asserts implementation** — `tests/test_board.py`: `for needle in ("dlg-report", … "renderMarkdown", "data-browse")` greps the page for JS identifiers; a rename breaks it while a broken picker passes. Also `Path.home()` makes that test environment-dependent rather than hermetic.

**3 hard violations, 5 judgement calls. Worst: `GET /api/fs` ships an undocumented, token-gated read surface, leaving `docs/api.md` and AGENTS.md invariant 8 both wrong.**


## Links

- Back to [[t3-workflow Index]]
