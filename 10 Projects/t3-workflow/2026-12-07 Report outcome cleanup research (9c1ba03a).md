---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3273c8a1-66c3-43c2-a3cd-c65f6051fac2%3Adelegate-task%3A9c1ba03a-cf86-40e1-a075-6073eae018b0"
project: "t3-workflow"
status: "interrupted"
settled: false
provider: "pi"
created: "2026-12-07T15:01:01.196Z"
updated: "2026-12-07T15:09:37.757Z"
source: "t3"
generated: true
---

# Report outcome cleanup research

- Project: [[t3-workflow Index]]
- Status: `interrupted`
- Harness: `pi`

## Transcript

### 2026-12-07 15:01 · user

Act as the research sub-agent for this task.

Research the remaining report-outcome residuals and write findings to `docs/report-outcome-cleanup-research.md` in the repo. Read-only code; do not modify code, do not commit, start no subagents.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow

Question: what is the smallest correct cleanup for these three residuals, and is a fourth latent defect hiding?

1. Duplicate capture paths: `watcher.py` reads `t3 thread show` directly and calls `outcomes_from_thread`, while `tickets/cli.py backfill` calls `tickets/outcomes.py:capture_thread_outcomes`. Compare exact behavior/error semantics/recording order. Recommend one path; say how to preserve the current `dev-outcome-error` event and tests (`tests/test_flow.py`, `tests/test_outcomes.py`).
2. Deliverables logic is repeated in `tickets/store.py:_deliverable_section`, `report()` Markdown, and `write_pr_body`. Propose one shared projection/helper that preserves all current empty states and escaping, without adding dependencies.
3. T3 `thread show --help` exposes only `--messages`; inspect the installed `t3` CLI/source/state DB (`statev2.sqlite`) to determine whether messages older than the last 100 can be read through a supported first-party interface. If not, state the hard limit and the best warning/evidence.
4. Scan `tickets/outcomes.py`, the report section of `tickets/store.py`, and `watcher.py` for one additional concrete correctness defect in this area (not style), with file:line and a test that would prove it.

Requirements: cite every claim to a primary source — this repo file:line, `t3 --help`, T3 source on disk, SQLite schema, or official Python docs. Mark inference clearly. Recommend the minimal design, not a rewrite. Under 900 words; include a "Recommendation" section with ordered steps and exact tests. Save the file and report its path.

### 2026-12-07 15:01 · assistant

I'll start by exploring the repo structure and the relevant files.


## Links

- Back to [[t3-workflow Index]]
