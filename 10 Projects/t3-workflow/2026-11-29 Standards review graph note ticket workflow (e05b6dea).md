---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A91161324-ddf5-4223-8dd6-2a60f8791336%3Adelegate-task%3Ae05b6dea-c64c-429b-977f-0e7f60ee2011"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-29T03:17:30.300Z"
provider: "pi"
created: "2026-11-29T03:14:40.809Z"
updated: "2026-12-06T03:17:46.924Z"
source: "t3"
generated: true
---

# Standards review: graph/note/ticket workflow

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-29 03:14 · user

Act as the review sub-agent for this task.

Read-only Standards review of the committed change in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 939a67b797e4f868edcca28fe355f25731df5ed3. HEAD: 53d4ccf28660cc17723ac04bffab0c7bd9b358b4. Working tree clean.
Diff command: `git diff 939a67b...HEAD` (one feature commit). Read the full diff and changed files.
Commits: `git log 939a67b..HEAD --oneline`.

Scope: graph hover info/help/theme, note Preview/Raw Markdown, backlinks scroll, Obsidian fallback; multiple ticket attachments with draft removal/persistence; automatic test-command discovery and custom toggle; prompt skill instructions; docs/tests/screenshots.

Standards sources: AGENTS.md (invariants, Python 3.12 stdlib-only, no new Python deps, hermetic tests, evidence, minimal in-scope changes), README.md, docs/architecture.md, docs/api.md, docs/operations.md, existing style in board/server.py, tickets/store.py, watcher.py, board/static/index.html, board/static/brain.js.

Smell baseline (judgement calls only): Mysterious Name; Duplicated Code; Feature Envy; Data Clumps; Primitive Obsession; Repeated Switches; Shotgun Surgery; Divergent Change; Speculative Generality; Message Chains; Middle Man; Refused Bequest. Repo standards override; skip tooling-enforced.

Report per file/hunk: (a) hard documented-standard violations; (b) smells; (c) concrete correctness/security/a11y/regression defects. Pay special attention to attachment list persistence, automatic test discovery state/waits, Markdown rendering safety, hover/layout status, focus/keyboard, and whether existing behavior regressed. Verify with tests/curl/local browser only if needed. Under 400 words. Do not edit/commit/push.

### 2026-11-29 03:14 · assistant

I'll start by reading the repository standards and the diff.

### 2026-11-29 03:17 · assistant

**make check: exit 0** (227 + 27 tests OK). Findings:

## Critical defects

**`tickets/store.py:205-218` — stored XSS in table cells.** `close_table()` emits `cells` from the raw line, bypassing `escape()`/`inline()`. Verified: `| <img src=x onerror=alert(1)> |` → `<td><img src=x onerror=alert(1)></td>`. That HTML goes out as `html` on `/api/brain/note` (server.py:581) and is injected via `createContextualFragment` (brain.js), on the board origin that holds the API token, from notes brain-sync generates out of ticket titles/bodies. Also falsifies the docstring ("Raw HTML never survives") and the new `test_markdown.py::test_html_is_escaped`, which only tests a paragraph.

**`tickets/store.py:804` + `watcher.py:94-98` — attachment prompt regression.** `next_ready()` still returns the raw row, so `attachments` is the string `"[]"`; `run_once` builds the prompt from it before claiming, and the new loop iterates the string. Verified output for a ticket with no attachments:
`Attachment (read it from this path when needed): [` / `…: ]`. Every dev prompt now carries two junk lines. `claim()`/`get()` normalise, so the shape is inconsistent across the store.

## Standards / smells

- **Duplicated Code, 6×**: the identical `normalise_attachments` block in `get/list/events/pending_approvals/…`; one `_with_attachments(row)` helper would have prevented the `next_ready` miss. In `events()` and `pending_approvals()` the block runs on tables without those columns, minting a meaningless `attachments: []` and naming approval/event rows `tickets`/`ticket`.
- **Security escalation** (`watcher.py:895-985`): the dev thread (influenced by ticket body and repo files) now chooses a shell command that `run_test` executes `shell=True` in the project dir, feeding release/push. Previously `test_cmd` was human-authored; no allow-list or approval gate.
- **AGENTS.md doc ownership**: `docs/operations.md` untouched although a new blocking/waiting procedure exists; invariant 12 ("a missing test command … never retry blindly") should note discovery.

## UI

- `index.html:~2465`: typing in the still-present "Attachment paths" field and submitting drops it — only the "Add path" button copies it into `attachmentPaths`. Old field worked on submit.
- Nested `.attach-list`: `#attachment-preview` has `class="attach-list"` and `renderAttachments()` appends another → two 180 px scroll boxes.
- `brain.js`: hover card is `role="status"` toggled on every pointer move → screen-reader chatter; mouse-only. No vertical clamp, so bottom nodes clip.
- Tests miss `next_ready`/`build_prompt`, table escaping, discovery timeout branch.

No edits made.


## Links

- Back to [[t3-workflow Index]]
