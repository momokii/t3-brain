---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3A3626c555-f324-47be-9f5c-2742fc6ac53c"
project: "t3-workflow"
status: "running"
settled: false
provider: "pi"
created: "2026-12-03T15:39:56.826Z"
updated: "2026-12-03T15:45:51.752Z"
source: "t3"
generated: true
---

# Final minor fixes

- Project: [[t3-workflow Index]]
- Status: `running`
- Harness: `pi`

## Transcript

### 2026-12-03 15:39 · user

Act as the implementation sub-agent for this task.

Fix the final-review Minor findings in the remediation branch (one small commit). Work from:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening

Findings:
1. `board/server.py` `_csp_nonce` is never reset; reset it in `_send` after the response body is written (after `_security_headers`/`end_headers`) so a later keep-alive JSON/metrics response cannot advertise an old nonce. Add a concise test if a clean seam exists; do not weaken HTTP/1.0 behavior.
2. `docs/api.md`: for the two tokenless POST aliases, say clients should send no body (the server does not drain an unexpected body); this is the documented usage and avoids keep-alive desync. Keep it accurate.
3. `docs/api.md`: remove the duplicated second `## GET /api/catalog` section (the first section already documents the route and POST alias). Add a `tests/test_docs.py` duplicate-`## ` heading assertion so this cannot recur.
4. `README.md`: the env-restore sentence says overrides point at “a temporary directory”; blank env values deliberately fall back to the state default, so say “a temporary directory or blank” (or equivalent).
5. `CHANGELOG.md`: the pinned-CI/audit bullet says the batch includes “header/token hardening”, which this remediation does not touch. Reword to accurately name API docs, data-driven backup families, hermetic tests and the browser artifact.
6. `docs/code-review-remediation-plan.md`: add a short tracked “Verification evidence and rulings” section with the real outputs: `make check` 311/27, fresh-clone result (run it), browser smoke 9/9 at 390/768/1440 with `T3_CHROME`, and the accepted stamp-knowledge/commit-atomicity/conditional deferrals. Do not claim anything you do not verify.
7. Check the `setUp` docstring placement in `tests/test_board.py`; if it is a bare string after statements, make it a real docstring at the top, otherwise leave it.

Run focused tests and `make check`; commit `docs: close final review minors`. Do not rewrite history/force-push; no source except the nonce one-liner. No subagents.
Report: status, commit, test summary, report path `/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/final-minor-fix-report.md`.

### 2026-12-03 15:39 · assistant

I'll start by exploring the remediation worktree and finding the relevant files.

### 2026-12-03 15:44 · assistant

Now let me make the changes. First the nonce reset:

### 2026-12-03 15:44 · assistant

Now remove the duplicated `## GET /api/catalog` section:

### 2026-12-03 15:44 · assistant

Now README and CHANGELOG:


## Links

- Back to [[t3-workflow Index]]
