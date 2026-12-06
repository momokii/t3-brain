---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A91161324-ddf5-4223-8dd6-2a60f8791336%3Adelegate-task%3Ad42563cc-d3ca-410d-8e62-67dddbcf6eee"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-29T04:08:12.355Z"
provider: "pi"
created: "2026-11-29T04:04:36.992Z"
updated: "2026-12-06T04:08:48.231Z"
source: "t3"
generated: true
---

# Standards review: backlinks/attachments/setup

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-29 04:04 · user

Act as the review sub-agent for this task.

Read-only Standards review in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 7d49d4cf7fd89321b0632b308a63e004901cc5c7. HEAD: 8d06e3ad157196b47236acfea3f7947b44c6545c. Clean tree.
Diff: `git diff 7d49d4c...HEAD`. Read all changed files and new `docs/backlink-ux-research.md`.

Scope: backlink filter/25-item window/Show more/Clear/count; graph native tooltips + Explain options; GET /api/attachments plus UI Open with token fetch/blob/new tab; prompt skill-source instructions; another-VM/update/agent prompt docs.

Standards: AGENTS.md invariants, Python 3.12 stdlib-only, hermetic tests, token/auth, evidence, minimal scope, docs ownership/English; README/docs/architecture/API/operations; existing style. Smell baseline: Mysterious Name; Duplicated Code; Feature Envy; Data Clumps; Primitive Obsession; Repeated Switches; Shotgun Surgery; Divergent Change; Speculative Generality; Message Chains; Middle Man; Refused Bequest. Report hard violations, smells, and concrete correctness/security/a11y/regression defects. Verify with tests/code/curl if useful. Under 400 words. No edits/commits.

### 2026-11-29 04:04 · assistant

I'll start by examining the diff and changed files.

### 2026-11-29 04:08 · assistant

**Verdict:** behaviour is sound and tested (`make check` exit 0; 230 + 27 tests), but there are one auth/doc-contract hard violation, one guaranteed-dead UI affordance, and doc-ownership drift.

**Hard violations**

1. **Auth posture undocumented/mismatched.** `GET /api/attachments` uses `_authorised()` (server.py:577), which returns `True` when `Handler.token == ""`; `docs/api.md`'s new section says "Token required", the Authentication paragraph (line 34) still lists only POST, `/api/fs` and `/api/brain/*`, and `AGENTS.md` invariant 8 is unchanged. In tokenless mode any tailnet device reads uploaded bytes — the data class `_brain_authorised` exists to protect ("note bodies are private"). Use `_brain_authorised`, or document the weaker posture and update invariant 8.
2. **Docs ownership.** `docs/installation.md` "Update an installed VM" duplicates `docs/operations.md` "Upgrade" and diverges: it never restarts `t3-bridge`. Per AGENTS.md procedures belong in `operations.md`. `docs/operations.md` "Where the state lives" omits `attachments/`, so the new user-visible state is undocumented and unbacked-up. README lines 160/171 (usage owner) still describe pre-change attachment/backlink behaviour.

**Concrete defects**

3. `renderAttachments` adds **Open** to every row (index.html:1968-1972), including paths typed or picked via `/api/fs` (1900, 2524). The server 400s anything outside the attachments dir, so a supported input gets a button that always errors. Hide/disable Open for non-uploaded paths.
4. `POST` (server.py:828) neither `expanduser()`s nor `resolve()`s the base and can return a relative path; `GET` (431) demands an absolute, resolved path. With `T3_ATTACHMENTS_DIR=~/x`, upload succeeds and Open can never work.
5. `openAttachment` drops the charset (`split(';')[0]`, 2026) and the server sends bare `text/plain` (server.py:453) — non-ASCII previews can mojibake. Send and preserve `text/plain; charset=utf-8`.
6. `_send_attachment` hand-rolls headers instead of `_send`, and `read_bytes()` is unbounded (the 20 MB cap is upload-only).

**Smells**

7. Inline allowlist exists twice — Python tuple (440), JS regex (2027); adding a type needs two edits. `renderBacklinks` (brain.js:723) re-implements `renderLinkList` (669): Duplicated Code.
8. Tests set `os.environ["T3_ATTACHMENTS_DIR"]` with no restore (test_board.py:729, 751) → order-dependent leakage; symlink escape, tokenless mode and the filter/show-more/focus logic are untested (id grep only).
9. `docs/backlink-ux-research.md` specifies a `<dialog>` preview, `noopener` and Retry; shipped code uses a new tab and `popup.opener = null` after open. Fix code or doc — README calls it "decisions".
10. CHANGELOG blank line splits the Added list (line 24).

Skills used: none matched (read-only standards review; no code edits).


## Links

- Back to [[t3-workflow Index]]
