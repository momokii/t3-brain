---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A2c11cd88-c169-42a0-b68a-b780fda5aee9%3Adelegate-task%3Adf1c1bb7-0f8f-4d32-9022-7b0ede5857c0"
project: "t3-workflow"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-06T00:59:20.161Z"
updated: "2026-12-06T01:37:11.948Z"
source: "t3"
generated: true
---

# Report outcome research T-0001/T-0002

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-06 00:59 · user

Act as the research sub-agent for this task.

Research the report-outcome gap for T-0001/T-0002 in t3-workflow. Read-only; do not edit code or state; create only `docs/report-outcome-research.md` in the repo.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow

Question: Why does the final report for a research ticket show no accessible files, no explanation of what happened, and no recommendations, even when the ticket's T3 thread and project branch contain research docs/fixes? Trace the actual data flow, not the intended one.

Evidence to inspect:
- live `tickets.sqlite` (read-only) rows/events for T-0001/T-0002; their reports under `~/.local/state/t3-workflow/reports/`; their branch diffs and research docs in the project repos;
- `tickets/store.py` `report_facts`, `report_sections`, `write_report`, `write_pr_body`;
- `watcher.py` `sync_threads`, `release`, `thread_show`, verification prompt/result;
- `board/server.py` report routes; `board/static/index.html` report dialog;
- `docs/report-structure.md` and `docs/usage.md` report claims;
- T3 thread `show --json` final assistant messages (read-only) to confirm the material exists.

Write a cited Markdown note with:
1. exact current behaviour with file:line and measured evidence;
2. root cause (which data is never captured/stored/rendered);
3. what is missing for research vs code tickets;
4. smallest candidate changes and their trade-offs (capture final assistant message, capture changed files/branch/PR, report section, backfill existing tickets);
5. acceptance/verification commands, and what is not testable.
Under 160 lines. Do not modify anything else. Return path + top findings.

### 2026-12-06 00:59 · assistant

I'll research this systematically. Let me start by loading the relevant skill and examining the repo structure.

### 2026-12-06 01:07 · assistant

Wrote `docs/report-outcome-research.md` (144 lines). Read-only otherwise; nothing else modified.

**Top findings**

1. **The report is a projection of the `tickets` row + `events` table only.** The dev thread's final assistant message is never read: `sync_threads()` calls `thread_show(..., messages=1)` and uses only `status`/`latestRunId` (`watcher.py:147,156-165`); the only dev text ever parsed is `TEST COMMAND:` (`watcher.py:966-976`). `verifier_reply()` exists but is wired only to the reviewer (`watcher.py:867-868`).
2. **Measured loss:** T-0001 run 1 has a 9,891-char `## Ringkasan` + v5 recommendation, run 6 adds 2,862; T-0002 run 1 has 7,007 chars. `grep -c 'Ringkasan'` / `'SEC-01'` in both reports = 0.
3. **No branch, PR, commit, or file list in the report.** `branch`/`pr_url` are stored (`store.py:697-703`) but `report_facts()` (`store.py:822-836`) never reads them. Branch appears once as an incidental History row; the compare URL appears nowhere. T-0001 changes 16 files, T-0002 17; the reports name 11 and 14 only inside reviewer prose, 5 and 3 never, and all HTML links are just the 6 TOC anchors. Thread `t3_link` is supported (`store.py:873,881`) but never passed.
4. **"Evidence and notes" is the last status note**, because `move()` overwrites `note` (`store.py:407-412`); release's "pushed …" replaces everything. There is no outcome field, no `rev-parse`, no `diff --stat` at release (`watcher.py:532-556`), and `write_pr_body()` never uses its `remote_url` despite promising "the link" (`store.py:489-527`).
5. **The earlier "fix" was reframing, not capture:** `fb3375f` added `docs/report-structure.md` and only rewrote the HTML lead paragraph; the spec (`report-structure.md:21,24`) encodes the same gap. The documented backfill command (`tickets/cli.py report`) only prints/`--out`, never writes `report_path` or `.html` (`cli.py:261-268`).
6. **Research-specific:** the deliverable is prose on the branch (V5_SCOPE/V5_RESEARCH/V5_PLAN/V5_SECURITY_AUDIT), while the test proof is unrelated; the report presents the docs only as objects of the reviewer's critique. Capture point matters: the latest dev turn is usually the review-fix message, not the original research conclusion, so per-turn outcomes are needed.

Candidate changes with trade-offs (render stored facts → capture dev outcome → capture change set → backfill → align PR body), acceptance commands, and the untestable limits are in the note. Skill used: `research`.


## Links

- Back to [[t3-workflow Index]]
