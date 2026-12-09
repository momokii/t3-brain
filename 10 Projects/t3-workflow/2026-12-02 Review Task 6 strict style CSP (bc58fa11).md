---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A6f4bd00b-3148-43d1-abc9-ed72bf5b56cc%3Adelegate-task%3Abc58fa11-7dd6-4d72-bee0-dd6a582afd01"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-02T00:59:27.135Z"
provider: "pi"
created: "2026-12-02T00:56:22.149Z"
updated: "2026-12-09T00:59:31.472Z"
source: "t3"
generated: true
---

# Review Task 6: strict style CSP

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-02 00:56 · user

Act as the review sub-agent for this task.

Review Task 6 (strict style CSP), read-only and task-scoped.

Read the brief:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-6-brief.md

Read the implementer report:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-6-report.md

Diff (read once):
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/review-d944218..809f0e5.diff

Base d944218; head 809f0e5.
Constraints: stdlib only; no visual/layout changes; all scripts/styles nonced; no unsafe-inline in script-src or style-src; existing page markers preserved; tests hermetic; no source outside named files except owning docs; make check green.

Do not re-run tests (report has evidence). Do not mutate. Do not spawn subagents.
Return concise: Spec Compliance (✅/❌/⚠️ file:line), Strengths, Issues (Critical/Important/Minor), Assessment. Under 300 words.

### 2026-12-02 00:56 · assistant

I'll review Task 6 against the brief, report, and diff.

### 2026-12-02 00:59 · assistant

## Spec Compliance
- ✅ Four inline `style=` → classes, identical declarations (`board/static/index.html:197,229,1379,550,724,752`).
- ✅ `<style>` nonced, every `<script>` still nonced (`board/server.py:522-527,705`); `_send_static` nonces `/guide` too.
- ✅ `style-src 'self' 'nonce-…'`, `unsafe-inline` gone everywhere (`board/server.py:512-519`).
- ✅ Tests: CSP + markup + class mapping (`tests/test_board.py:451-483`); existing markers untouched; hermetic; stdlib only.
- ✅ Commit touches only the 3 named files + 3 owning docs.
- ❌ **Not every served HTML is nonced** — see Important.

## Strengths
- Minimal, mechanical change; no competing selector beats the new classes (`.hint.board-note` 0-2-0, `.chip.approvals` 0-2-0), so rendering is provably equivalent.
- `_send_static` noncing covers `guide.html`, an edge the brief omitted — necessary, not scope creep.
- Per-response nonce retained under `no-store`; TDD evidence and a positive-control browser smoke.

## Issues
**Important**
1. `board/server.py:941-952` — the deleted-ticket HTML fallback (and the live `?format=html` branch) goes through `_send` without `_with_nonce`. Archived reports are full documents with a `<style>` block (`tickets/store.py:1026`), so they now render unstyled where `unsafe-inline` previously allowed it. Fix: nonce the body whenever `as_html`.
2. Report claim “no `.style.` in `brain.js`” is false — six CSSOM writes (`brain.js:422,423,427,560,876,877`). CSSOM property writes are exempt from CSP, so no violation, but the Second Brain view was never in the smoke, so the evidence is weaker than stated.

**Minor**
3. `docs/security-hardening-plan.md:11` still instructs keeping `style-src 'unsafe-inline'`, with no superseded note.
4. `test_pages_have_no_inline_style_attributes` regex `<[a-zA-Z][^>]*>` can false-pass a `style=` inside a tag whose earlier value contains `>`.

## Assessment
Approve after noncing the archived-report HTML path (one line). Otherwise correct, minimal, well-tested.


## Links

- Back to [[t3-workflow Index]]
