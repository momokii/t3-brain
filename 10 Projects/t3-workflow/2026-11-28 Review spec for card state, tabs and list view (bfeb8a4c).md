---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ad8f4227f-f8ff-43f3-82f8-aa25345186c6%3Adelegate-task%3Abfeb8a4c-df80-46e9-bc52-cd647a447663"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T09:43:08.448Z"
provider: "pi"
created: "2026-11-28T09:41:05.802Z"
updated: "2026-12-05T09:43:21.630Z"
source: "t3"
generated: true
---

# Review: spec for card state, tabs and list view

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 09:41 · user

Act as the review sub-agent for this task.

Spec review of /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 2f9a8ad. Diff: `git diff 2f9a8ad...HEAD`. Commits: `git log 2f9a8ad..HEAD --oneline` (46ed640).

Read-only. Do not edit, commit or push. Report in chat only.

Spec, verbatim from the owner:
1. "secara umum pada tiap card-nya saya ingin seperti juga ada 'live' conditionnya itu statusnya gimana pada section tersebut, utamanya jika pada review atau implementation, maksudnya apakah masih ongoing, atau loading sesuatu atau gimana gitu dijelaskan dengan proper"
2. "termasuk memastikan seperti yang sebelumnya sudah dikatakan adalah dimana ketika ada error bisa retry dengan tombol tersedia di card terkait"
3. "pada report ini, instead of di jadi satu halaman, gimana misal tiap section kamu dapat terbagi dengan jelas di bagi per pages ada bisa ganti pages/halaman didalam modal itu dengan proper, seperti ada top bar gitu menu per menunya"
4. "termasuk sepertinya saya ingin juga, even sudah di selesai, bisa melihat live record sebelumnya ketika proses itu dijalankan"
5. "sekarang di card tidak bisa dihapus kah? jadi akan numpuk? ... buatkan versi lain seperti list ... dengan tampilan yang proper dan best practices juga"
6. "semuanya sudah selesai? dan tidak ada issue sudah dipastikan?"

Relevant files: board/server.py (thread_snapshots, report?format=json), tickets/store.py (report_sections), board/static/index.html (card state line, retry/delete, report tabs, list view, deep links), tests/test_board.py, docs.

Brief: (a) missing/partial requirements; (b) unasked behaviour; (c) implemented-looking-wrong. Specifically judge: does the card line actually say "ongoing/loading" for review and in-progress; is retry only on blocked (what about a failed test in in-progress?); do report tabs work for a deleted ticket; is the list view accessible and complete; was the global-state shadowing bug the only one? Quote the spec line. Under 400 words. One-line count + worst finding.

### 2026-11-28 09:41 · assistant

I'll review the diff against the spec.

### 2026-11-28 09:43 · assistant

**Spec review — `git diff 2f9a8ad...HEAD`, 1 commit (`46ed640`). `make check` passes (27+ tests).**

**(a) Missing / partial**

- Spec 1 — *"utamanya jika pada review atau implementation … apakah masih ongoing, atau loading sesuatu"*: the card line prints raw T3 vocabulary (`thread running`, `reviewer completed`), not an "ongoing/loading" statement, and it only exists once the projection DB has a run/turn item. A just-claimed thread (`thread_id` set, no rows) shows **no line at all** — exactly the "loading something" moment. No line for `testing` (test command running), `ready` (queued) or approval-waiting. Worse: during `review`, if `verify_thread_id` is not yet set (`watcher.py` attaches it only after `t3 thread start` returns), the fallback `t.thread_state` renders the **dev thread's `completed`** — the review card reads finished while review has not started.
- Spec 2 — *"ketika ada error bisa retry dengan tombol tersedia di card terkait"*: retry exists only for `status === 'blocked'` (card *and* list). Failed thread in `in-progress`/`review` before the watcher blocks it has no retry; and retry moves to `ready`, discarding the failed stage (a blocked review restarts dev).
- Spec 5 — delete is on every non-`done` card and in the list, but mid-flight tickets (`in-progress`, `review`) can be deleted while the watcher holds them. List view: the header chips (`counts`: approvals + per-status summary) are **never updated** in list mode because `render()` returns early, and pending approvals are not actionable there at all.

**(b) Unasked** — `?format=sections` alias; `/#list` unconditionally writes `localStorage.boardView='list'` (a deep link silently flips the persisted preference); `live` label now appears on any ticket with a `thread_id`, including `ready` after a retry.

**(c) Implemented-looking-wrong** — the deleted-ticket report path: `report_sections` 404s, the fallback fetches `?format=html`, and the server serves the saved **standalone document** (`REPORT_STYLE` with `body{…}main{…}`), which the client assigns with `innerHTML` into `#report-body` — page-level CSS leaks into the board. Also the markdown fallback was dropped, yet `docs/usage.md` still says *"falls back to the markdown"*, and `api.md`/`CHANGELOG.md` promise deleted tickets keep their report reader.

**Reply to 6 — no, not done.** Worst: **delete → report injects a full document whose `<body>/<main>` styles bleed into the board**, so the new delete button's own promise ("its report … is kept") is broken in the UI.


## Links

- Back to [[t3-workflow Index]]
