---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3Aa2351e7c-bf59-4ac6-bd86-47a45a8fa3b2"
project: "t3-workflow"
status: "running"
settled: false
provider: "pi"
created: "2026-12-03T13:44:59.879Z"
updated: "2026-12-03T13:45:00.870Z"
source: "t3"
generated: true
---

# Fix remediation Task 1 docs

- Project: [[t3-workflow Index]]
- Status: `running`
- Harness: `pi`

## Transcript

### 2026-12-03 13:44 · user

Act as the implementation sub-agent for this task.

Fix the review findings for remediation Task 1 in the t3-workflow worktree.

Read brief/report:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-1-brief.md
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/task-1-report.md

Findings:
1. Important — `docs/api.md:48` says `POST /healthz` is “the only POST on the board without the token.” False: `POST /api/catalog` (`board/server.py:1197-1201`, and pre-existing) is also tokenless. Fix the docs: add `POST /api/catalog` to the route table/auth explanation as a read-only tokenless alias, and reword “only” accordingly. Also ensure `AGENTS.md` invariant 8 (“Every POST passes through X-Board-Token”) is corrected to say every *mutating* POST, with the two read-only exceptions named; docs only.
2. Minor — `docs/api.md:53` “Content-Length: 0 is not” is an ungrammatical fragment; reword to a complete sentence while keeping the test assertions robust.
3. Minor — `docs/operations.md:269` shortens the metrics content type; use the exact `text/plain; version=0.0.4; charset=utf-8`.
4. Minor — `tests/test_docs.py:131` pins a fragile exact phrase “missing, negative or”; make the body-handling assertion less rewrap-sensitive if easy.

Do not touch source code, CSP, backup, CI, or history. Run `python3 -m unittest tests.test_docs -v` and `make check`; commit `docs: correct tokenless POST exceptions` (or amend the Task 1 docs commit? Prefer a new fix commit). Append a fix report to the Task 1 report file.
Report back: status, commit, one-line test summary, report path.


## Links

- Back to [[t3-workflow Index]]
