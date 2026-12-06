---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A318f4944-f191-436b-a289-44a4cfc7040e%3Adelegate-task%3A784ab477-419b-41f5-8996-23e380fd01da"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-29T05:47:22.595Z"
provider: "pi"
created: "2026-11-29T05:44:55.478Z"
updated: "2026-12-06T05:47:50.605Z"
source: "t3"
generated: true
---

# Final Spec review: UI/attachments/setup

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-29 05:44 · user

Act as the review sub-agent for this task.

Read-only Spec review in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 7d49d4cf7fd89321b0632b308a63e004901cc5c7. HEAD: fcc8a254125b7619e0f5db5d25f2f3e3f939de16. Clean tree.
Diff: `git diff 7d49d4c...HEAD`.

Requirements to verify literally:
1. Backlink block: research search/pagination, handle hundreds without awkward horizontal/sidebar scroll.
2. Graph options: users need contextual help/tooltips, including depth/local graph examples.
3. Attachments: must be openable after attach, multiple files, remove, preview, no horizontal scroll at narrow widths.
4. Required markers: `*` must sit beside the field label, not on a separate line.
5. Prompt/setup: instruct agents to use valid/official sources and only installed skills; result should be usable.
6. Docs: keep everything updated, including install/update on another VM; agent-able without mistakes.
7. General: E2E proper, production-ready, no regressions.

Read docs/backlink-ux-research.md, docs/installation.md, docs/agent-setup.md, docs/usage.md, docs/api.md, docs/second-brain.md, board/static/guide.html, current code/tests. Report missing/partial requirements, scope creep, wrongly implemented behaviour, stale docs, and test gaps. Under 400 words. No edits/commits.

### 2026-11-29 05:44 · assistant

I'll start by getting the diff and reading the specified docs.

### 2026-11-29 05:47 · assistant

`make check` → 233 tests OK (2 skipped), 27 bridge tests OK. No edits made.

## Verdict by requirement

1. **Backlink block — PASS.** Research doc is sourced (MDN/WCAG/APG) and implemented: search filter, 25-item window, `Show more` with focus moved to the first new row, `role="status"` count, visible **Clear**, 24px targets, `overflow-wrap: anywhere` (no horizontal scroll). Counts stay static while filtering.
2. **Graph options — PASS (partly weak).** `title` on every control + "Explain options" dialog with concrete depth/local-graph examples ("1 = direct neighbours only; select a note first"). Weakness: `title` tooltips are pointer-only; keyboard/SR users depend on the dialog, and the inline "Explain options" button lives inside the collapsed `<details>`, so it is invisible until Graph options is opened.
3. **Attachments — PARTIAL.** Multiple files, Remove, no horizontal scroll (`overflow-x: hidden`, `min-width: 0`, ellipsis, `flex: none` buttons), Open works and is token-gated. But "preview" is a fetched **new tab**, not an in-app dialog; images get no `alt` (SC 1.1.1), text is not truncated/`<pre>`. `docs/backlink-ux-research.md` §3 itself calls the dialog preview the "next refinement" — so the literal requirement is only loosely met.
4. **Required markers — PASS.** `.req` is now an inline child of each `<label>` with `display: block` + `margin-left: 3px`; `aria-hidden` keeps accessible names clean. No test guards the single-line property (only `class="req"` presence), so a regression would pass CI.
5. **Prompt/setup — PASS.** Dev, verifier and test-discovery prompts (watcher.py:103, :628, :946) require installed skills, reading `SKILL.md`, naming or saying none fits, and official sources. Copy-paste install prompt in `docs/agent-setup.md` stops on unavailable URLs instead of guessing.
6. **Docs — MOSTLY UPDATED.** `installation.md` gains "Another VM" and "Update an installed VM"; `operations.md` gains backup-first upgrade. Stale: `board/static/guide.html:440` still says backlinks "carry counts and scroll independently… usable", omitting filter/window/Clear — the in-app guide was only half-updated.

## Bugs / wrongly implemented

- **Tokenless dev regression, undocumented.** `POST /api/attachments` moved from `_authorised()` to `_brain_authorised()`: a board started without `--token` can no longer upload, unlike every other POST. `docs/api.md` still says only "the brain routes refuse… when no token is configured"; the test asserts 401, so it is deliberate but neither documented nor justified in the research.
- **Download path ignores its own research.** Research §3 says use `new Blob([data], {type:'application/octet-stream'})`; `openAttachment` re-wraps the server blob (e.g. `text/html`), relying solely on `<a download>`. Also `popup.opener = null` instead of the recommended `noopener` feature.

## Scope creep

`attachments_openable` is added to every `/api/tickets` row (per-ticket `is_file()` on each poll) and undocumented in `docs/api.md`; frontend index-alignment fallback (`ticket.attachment_path` case) leaves Open hidden.

## Test gaps

No JS/E2E coverage at all (filter, focus-after-more, Open, popup/blob); no required-marker layout assertion; no 413/50 MB cap test; no assertion on the new skill/source prompt wording.


## Links

- Back to [[t3-workflow Index]]
