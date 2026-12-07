---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A13036c55-83d7-44d4-a4d2-afe3093abd3f%3Adelegate-task%3Aada3efcb-4148-4b26-a40f-da73dc00e797"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-30T15:50:19.046Z"
provider: "pi"
created: "2026-11-30T15:43:37.126Z"
updated: "2026-12-07T15:50:42.429Z"
source: "t3"
generated: true
---

# Final security review: nonce/rate/preview

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-30 15:43 · user

Act as the review sub-agent for this task.

Read-only final security review of the newest commit in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 0b809164b4ba990cdb2024eab75bd218947ef94c. HEAD: c80af211f79092645cb570fff5d39bfb8499918f. Clean tree.
Diff: `git diff 0b80916...HEAD`. Read `docs/security-hardening-plan.md`, `docs/security.md`, changed board/server.py, board/static/index.html, tests/test_board.py.

Scope: nonce-based CSP, per-process rate limiting for answer/watcher/attachments, attachment image/text preview dialog, docs.
Report only concrete security/correctness/a11y defects or missed requirements with evidence (file/line). Check: nonce is on all required scripts and CSP doesn't still allow unsafe-inline scripts; rate limiter can't be bypassed or break normal flow; attachment modal cannot render HTML/same-origin or lose focus; no new token leak; tests hermetic. Under 300 words. No edits.

### 2026-11-30 15:43 · assistant

I'll start by examining the diff and the relevant files.

### 2026-11-30 15:50 · assistant

**Verdict: no blocking security defect.** Implementation is sound: nonce is per-response (`board/server.py:582-585`) and set before `_send` → `_security_headers()` (`:425-431`, `:603`), `script-src` no longer carries `unsafe-inline` (`:415-422`), all four `<script>` tags get the nonce, no inline handlers/`javascript:` exist, no `innerHTML` added (only `textContent`/`replaceChildren`), rate limits run after `_authorised()` so an unauthenticated client cannot exhaust them, no new token path. `make check`: 235 + 27 tests, OK.

Findings (non-blocking):

1. **Stale doc contradicts the change — `docs/security.md:72`**: residual-risk item 7 still says "**PDF/image previews** use browser viewers in a new tab", while `:48` in the same file says images/text now open in-app. Only PDFs use a tab. Must be corrected.

2. **Missed acceptance requirement — `docs/usage.md:312`**: still "Open … shows it in a new tab (PDF/image/text)". The plan's own acceptance (`docs/security-hardening-plan.md:55`) requires `security.md`, `usage.md` and `guide.html` to be updated; `usage.md` (and `guide.html`, which says nothing about previews) were not touched.

3. **Dead CSS, specificity — `board/static/index.html:200` vs `:260`**: `dialog.mid { width: min(640px,94vw) }` (0,1,1) overrides `.attachment-dialog { width: min(840px,94vw) }` (0,1,0), so the intended 840 px preview never applies.

4. **Test cannot catch a CSP regression — `tests/test_board.py:411`**: `assertNotIn("script-src 'self' 'unsafe-inline'", csp)` only rejects that exact substring; `script-src 'self' 'nonce-X' 'unsafe-inline'` (or `'unsafe-eval'`) passes. Assert on the parsed `script-src` directive instead.

Tests are hermetic: `T3_ATTACHMENTS_DIR` is restored via `addCleanup` (`tests/test_board.py:113-116`) and `rate_limiter.clear()` runs in setUp (`:198`).


## Links

- Back to [[t3-workflow Index]]
