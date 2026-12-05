---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ad8f4227f-f8ff-43f3-82f8-aa25345186c6%3Adelegate-task%3Ac97f29f8-fc8a-48cf-9886-4671709eb1b0"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T09:43:39.646Z"
provider: "pi"
created: "2026-11-28T09:41:05.742Z"
updated: "2026-12-05T09:44:21.653Z"
source: "t3"
generated: true
---

# Review: standards for card state, tabs and list view

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 09:41 · user

Act as the review sub-agent for this task.

Standards review of /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: 2f9a8ad. Diff: `git diff 2f9a8ad...HEAD` (three-dot). Commits: `git log 2f9a8ad..HEAD --oneline` (46ed640).

Read-only. Do not edit, commit or push. Report in chat only.

Documented standards: AGENTS.md (invariants 1-11, stdlib only, hermetic tests, board token rules, docs in English), docs/architecture.md, docs/api.md, docs/usage.md. The repo overrides the baseline.

Baseline smells (judgement calls only): Mysterious Name; Duplicated Code; Feature Envy; Data Clumps; Primitive Obsession; Repeated Switches; Shotgun Surgery; Divergent Change; Speculative Generality; Message Chains; Middle Man; Refused Bequest.

Brief: report per file/hunk (a) documented-standard violations, citing file + rule; (b) baseline smells, named and quoted. Hard vs judgement calls. Skip tooling-enforced things. Pay attention to: the new `thread_snapshots` DB reads (auth, N+1, failures), `report_sections` duplication with `report_html`, the JS in `board/static/index.html` (global `state` shadowing was just fixed), and whether docs owners were updated. Under 400 words. One-line count + worst finding.

### 2026-11-28 09:41 · assistant

I'll start by reading the documented standards and the diff.

### 2026-11-28 09:43 · assistant

**Verdict: 46ed640, 7 files. `make check` green (200 + 27 tests). 4 hard doc violations, 6 judgement calls. Worst: `docs/architecture.md:30` still says the repo reads `statev2.sqlite` "for two things only", while `/api/tickets` now reads runs and turn items for every card on a 15 s poll.**

**Hard — documented standard broken**

1. `docs/usage.md:271` — "A report written before the page existed … still opens: **the dialog falls back to the markdown**." Code now falls back to `?format=html` (`index.html` `openReport` catch). The paragraph above was rewritten in this commit and this sentence was left behind (AGENTS.md: owner doc updated in the same commit).
2. `README.md:150` — "**Report** downloads the ticket's markdown report." README is the named usage owner; the report is now `?format=json` tabs with markdown as a link, and nothing records `/#list`, retry or delete.
3. `docs/architecture.md:30` — the two-things-only claim; `thread_snapshots` adds two table reads to the list endpoint. Pre-existing wording was already loose (`thread_log`), but this commit makes it wrong for *every* card and did not touch the doc.
4. `docs/api.md:261` — `?format=json` documented; `as_json = wanted in ("json", "sections")` accepts an undocumented `sections` alias (endpoint owner incomplete; Speculative Generality).

**Judgement — baseline smells**

- `board/server.py#thread_snapshots`: **N+1** — two `SELECT`s per unique thread inside a `for`, 2N per request, on the endpoint polled every 15 s (`setInterval(…load…, 15000)`). Index-backed for `turn_items(thread_id, ordinal)`, so cheap, but one `where thread_id in (…)` + group-by is the honest shape.
- Same function: `except sqlite3.Error: return result` — returns *partial* state silently; "thread has no run" and "DB unreadable" are indistinguishable on the card, and `api.md:97` never says `null` means that. Invariant 2's "not swallowed" stops at claims, so judgement, not violation.
- `tickets/store.py` `report_html`: calls `self.get()`, then `report_sections()` calls `get()` **and** `events()` again — ticket row and full event list fetched twice per render (`write_report` renders twice). Not duplication of code, duplication of work.
- **Duplicated Code**: card actions built inline in the card (`retry`, `live/history`, `delete`) versus `listAction()` + `renderList()` repeating the same three-action contract; two renderers, one rule set.
- `renderReportTabs`: `tab.role = 'tab'` property where everything adjacent uses `setAttribute` — inconsistent idiom in the file whose `state` shadowing was just fixed.
- The deleted comment "The server escapes every ticket field, so the fragment is trusted markup." guarded the exact `content.innerHTML = section.html` and `report-body.innerHTML = await response.text()` that remain — the repo records security assumptions in comments; this one now rests on nothing.
- Tabs: `role="tabpanel"` panels have no `tabindex="0"` (APG); arrow keys promised by `docs/usage.md` are implemented.

No skill file loaded — read-only review brief; evidence is the diff plus `make check`.


## Links

- Back to [[t3-workflow Index]]
