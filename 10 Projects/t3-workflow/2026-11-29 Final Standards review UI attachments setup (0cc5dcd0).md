---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A318f4944-f191-436b-a289-44a4cfc7040e%3Adelegate-task%3A0cc5dcd0-5d4f-4be6-b8c7-4ebcf371e07f"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-29T05:49:48.355Z"
provider: "pi"
created: "2026-11-29T05:44:55.386Z"
updated: "2026-12-06T05:49:50.677Z"
source: "t3"
generated: true
---

# Final Standards review: UI/attachments/setup

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-29 05:44 · user

Act as the review sub-agent for this task.

Read-only Standards review in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 7d49d4cf7fd89321b0632b308a63e004901cc5c7. HEAD: fcc8a254125b7619e0f5db5d25f2f3e3f939de16. Working tree clean.
Diff: `git diff 7d49d4c...HEAD`. Commits: 8d06e3a, aac6d0d, a4cc184, e008478, fcc8a25.

Scope: backlink filter/windowing; native graph tooltips/help; token-guarded attachment GET and UI Open; attachment row/responsive layout; required markers; prompt skill/source rules; VM install/update docs; new screenshot/research.

Read all changed files, docs, tests and `docs/backlink-ux-research.md`. Standards sources: AGENTS.md invariants (token, stdlib-only, hermetic tests, evidence, docs ownership), README/docs/architecture/API/operations, existing style. Baseline smells: Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest.

Report hard violations, smells, and concrete correctness/security/a11y/regression defects. Pay special attention to attachment auth/containment, decoding, blobs, error states, responsive overflow, docs ownership, test hermeticity. Verify with tests/curl if useful. Under 400 words. No edits/commits.

### 2026-11-29 05:44 · assistant

I'll start by examining the diff and the changed files.

### 2026-11-29 05:49 · assistant

## Standards review — `7d49d4c...fcc8a25`

Verification: `make check` → 233 + 27 tests pass. Probe of a live handler confirmed containment (traversal, symlink-out, relative, 51 MB → 413), html/svg → `attachment` + `nosniff`. Auth model is sound; the defects below are the rest.

**Correctness / security**

1. `POST /api/attachments` switched `_authorised()` → `_brain_authorised()`. A board with no token configured (api.md: "even if the rest of the board runs without one") now 401s every upload *and* every Open, with the message "invalid token" when no token exists. `test_brain_routes_stay_closed_without_a_configured_token` enumerates that route class but was not extended to the two attachment routes.
2. `_send_attachment`'s `resolved is None` branch re-derives containment (Duplicated Code) and mislabels: a directory inside `T3_ATTACHMENTS_DIR` — including the base itself — returns `400 attachment is outside the state folder` (confirmed).
3. Inline allowlist is exact-match `text/plain`, so `.md` → `text/markdown`, `.csv`, `.json`, `.log` all download, while usage.md promises "PDF/image/text" — and a PRD `.md` is this project's normal attachment.
4. `mimetypes.guess_type` reads the host's `/etc/mime.types` (`.webp` is absent from CPython's builtin map), so a *security* allowlist varies by host/container and is untested against a minimal image.
5. GET caps at 50 MB while upload caps at 20 MB (undocumented, and `read_bytes()` per threaded request); api.md documents the POST limit only.
6. `attachments_openable` is a positional parallel array zipped client-side by index (`filter((path, index) => arr[index])`) — silent misalignment if either side changes; a map or per-row flag is sturdier. It is also unauthenticated filesystem-existence data on the open `GET /api/tickets`, recomputed per poll, and undocumented (api.md line 110 owns response fields).

**Accessibility**

7. Priority's `<span class="req" aria-hidden="true">*</span>` sits on a `<select>` with no `required`; the only "required" signal is hidden from AT, while the legend's `*` is *not* hidden (inconsistent announcement).
8. Research §4 prescribes error state with `role="alert"` + **Retry** and a **Clear filter** label; shipped code has neither (toast, "Clear"), yet §4 carries no "implemented" marker like §3.

**Docs / tests**

9. `docs/backlink-ux-research.md` is a second research home although AGENTS.md assigns "design and measured facts" to `RESEARCH.md`; its Sources collapse WCAG links to `…/info-and-relationships.html`, contradicting this diff's own "do not invent links" rule.

Minor smells: `_brain_authorised` now governs attachments (Mysterious Name); `attachment_target` reaches into `Handler.attachment_dir` while callers pass `self.attachment_dir`. Prompt-skill changes are untested.


## Links

- Back to [[t3-workflow Index]]
