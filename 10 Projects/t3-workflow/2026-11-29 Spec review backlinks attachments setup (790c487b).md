---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A91161324-ddf5-4223-8dd6-2a60f8791336%3Adelegate-task%3A790c487b-2534-4813-8385-065990234eca"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-29T04:06:42.442Z"
provider: "pi"
created: "2026-11-29T04:04:37.076Z"
updated: "2026-12-06T04:06:48.156Z"
source: "t3"
generated: true
---

# Spec review: backlinks/attachments/setup

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-29 04:04 · user

Act as the review sub-agent for this task.

Read-only Spec review in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 7d49d4cf7fd89321b0632b308a63e004901cc5c7. HEAD: 8d06e3ad157196b47236acfea3f7947b44c6545c. Clean tree.
Diff: `git diff 7d49d4c...HEAD`.

Current user requirements (check literally):
1. Too many backlinks: research and provide search and/or pagination; UI UX audit.
2. Graph options still feel unexplained: add help/tooltips/context for users.
3. Attached files should be openable after attach.
4. Prompt/setup instructions must require valid/official sources when using skills or external setup; results should be usable.
5. Docs must always be updated, including how to update and install on another VM, agent-able without mistakes.

Read docs/backlink-ux-research.md, docs/installation.md, docs/agent-setup.md, docs/usage.md, docs/api.md, docs/second-brain.md, guide and code. Report: (a) missing/partial requirements (quote note); (b) scope creep; (c) wrongly implemented; (d) docs overclaim/stale; (e) test gaps. Under 400 words. No edits/commits.

### 2026-11-29 04:04 · assistant

I'll start by examining the diff and the docs.

### 2026-11-29 04:06 · assistant

**Spec review — 7d49d4c..8d06e3a**

**(a) Missing / partial**
- Req 4 is only half met. `guide.html`/`docs/usage.md:347` still describe the old prompt ("check available skills and use the ones that fit"). No prompt requires *valid/official* sources for external setup inside tickets — only `docs/agent-setup.md`'s new copy-paste block does ("Use only primary, official sources for external software"), and no prompt asks for results that are usable/re-checkable. `build_prompt`/`build_verifier_prompt`/`discover_test_command` got "read the skill file… say none fits" only.
- Req 3: Open is a new-tab/download, not the recommended dialog. `research §3` prescribes "`<dialog>` for images and text… `alt`… truncated… return-focus-on-close" plus PDF-only tabs; code opens every viewable type in a popup with no alt, no truncation, no focus return.
- Req 1 "UI UX audit" exists only as research §1/§4 copy table; no audit of the rest of the note dialog.

**(b) Scope creep**
- `docs/backlink-ux-research.md §2` (list vs listbox vs table) and §3 (attachment architecture) go well past "research backlink search/pagination". Three prompt rewrites in `watcher.py` for one requirement.

**(c) Wrongly implemented**
- `board/server.py:449` builds `Content-Disposition` from `resolved.name` filtering only printable/quotes; a name with non-latin-1 chars (`照片.txt`) makes `send_header` raise `UnicodeEncodeError` → 500 on Open. Verified in isolation.
- Open appears on *every* attachment row, including pasted/browsed absolute paths outside the attachments folder, which always return `400 "attachment is outside the state folder"`. `docs/usage.md` admits those "are not served" but the UI still offers Open.
- Req 3 reachability: attachments render only in the New/Edit dialog (`#attachment-preview`); there is no read-only ticket view listing them, so "openable after attach" requires opening Edit.

**(d) Docs overclaim / stale**
- `docs/api.md:33` auth paragraph still says the token is needed on "every `POST`, and on `GET /api/fs`… and `/api/brain/*`" — omits the new token-guarded `GET /api/attachments`.
- `docs/backlink-ux-research.md:3` says "the tree already has an in-progress filter + Show more and a `GET /api/attachments` route" — stale framing; this commit ships them. README calls it "sourced decisions", but §3's dialog recommendation is contradicted by the code.
- `docs/usage.md` "shows it in a new tab (PDF/image/text)" — `.md` attaches as `text/markdown` and downloads instead.

**(e) Test gaps**
- No JS coverage of `filteredBacklinks`/`renderBacklinks`/Show-more focus; tests assert static IDs only.
- No test for filename header sanitisation or non-ASCII names; no test that a saved ticket's attachments are openable from the board.
- New tests set `os.environ["T3_ATTACHMENTS_DIR"]` without `addCleanup`, leaking state across tests (violates the hermetic-tests rule).

`make check` passes (27 bridge + board/watcher suites, exit 0).


## Links

- Back to [[t3-workflow Index]]
