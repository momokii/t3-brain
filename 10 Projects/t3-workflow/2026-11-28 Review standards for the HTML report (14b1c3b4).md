---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A0a3875f3-b7d8-4b2a-a2ab-20acd7db9556%3Adelegate-task%3A14b1c3b4-932c-437d-80c5-ca0d279147e4"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T07:19:32.746Z"
provider: "pi"
created: "2026-11-28T07:18:17.424Z"
updated: "2026-12-05T07:20:17.914Z"
source: "t3"
generated: true
---

# Review: standards for the HTML report

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 07:18 · user

Act as the review sub-agent for this task.

Standards review of /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: f357ca4. Diff: `git diff f357ca4...HEAD` (three-dot). Commits: `git log f357ca4..HEAD --oneline` (25b85cf).

Read-only. Do not edit, commit or push. Report in chat only.

Documented standards: AGENTS.md (invariants 1-11, stdlib only, hermetic tests, docs in English, board token rules), docs/architecture.md, docs/api.md, docs/usage.md. The repo overrides the baseline.

Baseline smells (judgement calls only): Mysterious Name; Duplicated Code; Feature Envy; Data Clumps; Primitive Obsession; Repeated Switches; Shotgun Surgery; Divergent Change; Speculative Generality; Message Chains; Middle Man; Refused Bequest.

Brief: report per file/hunk (a) documented-standard violations, citing file + rule; (b) baseline smells, named and quoted. Hard vs judgement calls. Skip tooling-enforced things. Under 400 words. One-line count + worst finding in this axis.

### 2026-11-28 07:18 · assistant

I'll review the diff against the documented standards.

### 2026-11-28 07:19 · assistant

**Skills used:** none matched (review against repo standards; no Go/UI skill applies).

Verified: `make check` green (bridge 27 tests + tickets/board/watcher suites).

## Hard — documented standards

1. **`docs/operations.md:125` not updated.** `tickets/store.py:367` writes `T-xxxx.html` next to the markdown on every release, but the inventory still reads `` `T-xxxx.md`, `T-xxxx.pr.md` `` / "one pair per finished ticket". AGENTS.md: "procedures → `docs/operations.md`" in the same commit. Same drift at `docs/architecture.md:49` (`report_path` = "files written on completion", now one of two).
2. **One commit, three changes.** AGENTS.md Git: "one logical change per commit". `feat(report)` also carries the unrelated `fsTarget/fsMode/fsCurrent → fsState` refactor (`board/static/index.html:878-946`) and the `test_board.py` folder-picker rewrite (home → temp dir).
3. Invariants 1–11 otherwise hold: `report_html` reads only through `get()`/`events()`, POST token rules untouched, evidence regenerated not hand-edited, escaping tests added (invariant 8's GET scope unchanged).

## Judgement — baseline smells

- **Duplicated Code (worst):** `report()` (`store.py:626-673`) and `report_html()` (`693-765`) enumerate the same field set twice, and have **already drifted**: markdown emits `Started` (`verify_started_at`), the HTML omits it. Any new field is Shotgun Surgery in two functions; the shared `facts`/lines clump wants one source.
- **Speculative Generality:** `report_html(self, ticket_id, t3_link="", document=False)` — `t3_link` has zero callers in either renderer, guarded by a dead `if t3_link`.
- **Duplicated Code (implicit convention):** `.with_suffix(".html")` is derived independently in `store.write_report` and `bridge/t3_bridge.py:693`; the bridge silently falls back to `.md`, so a store-side rename degrades the Telegram document with no log. A `report_html_path()` would hold the convention once.
- **Duplicated Code (minor):** `board/server.py` computes `kind = "text/html…" if as_html else "text/markdown…"` twice in one branch (lines 289, 293).
- **Mysterious Name:** `test_folder_picker_needs_the_token_and_stays_inside_home` no longer touches home; the "stays inside home" half now asserts nothing.
- **Divergent Change pressure:** `REPORT_STYLE` (CSS) plus HTML assembly live on `TicketStore`, whose documented job is state, claims, proofs. Borderline — `docs/architecture.md:23` does grant the store "reports".

Nit: tooltip renders "attempt 0 of a budget of 2" when `verify_attempt` is unset (`|| 0`).

**Count:** 2 hard, 6 judgement. **Worst:** two report renderers that duplicate the field set and have already diverged.


## Links

- Back to [[t3-workflow Index]]
