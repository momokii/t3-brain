---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3A3626c555-f324-47be-9f5c-2742fc6ac53c"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-03T15:53:30.652Z"
provider: "pi"
created: "2026-12-03T15:39:56.826Z"
updated: "2026-12-10T15:54:08.837Z"
source: "t3"
generated: true
---

# Final minor fixes

- Project: [[t3-workflow Index]]
- Status: `completed`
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

### 2026-12-03 15:53 · assistant

**Status:** COMPLETE — final review Minors closed in one commit, nothing pushed or rewritten.

**Commit:** `fb6bbd2 docs: close final review minors` (base `9d5d11c`, 7 files, +82/−44)

**Findings**
1. `board/server.py`: `self._csp_nonce = ""` after `wfile.write(body)` in `_send`; `protocol_version` untouched (HTTP/1.0 stays one response per connection). New unit test `test_a_sent_response_does_not_leave_its_nonce_behind` (socket-free handler stub): asserts the HTML CSP carried the nonce, the instance value is cleared, and a following JSON response advertises none. Deleting the line fails the test.
2. `docs/api.md`: both tokenless POST aliases now say send no body, in the auth paragraph and both route sections (code confirms `do_POST` never calls `_payload()` there).
3. Removed the duplicated second `## GET /api/catalog` block; added `tests/test_docs.py::test_no_doc_repeats_a_level_two_heading` for `README/SECURITY/AGENTS/RESEARCH/docs/*.md` (skips `CHANGELOG.md`, which already repeats `## [Unreleased]` three times — pre-existing, untouched). Guard proven non-vacuous.
4. README: "a temporary directory (or blanks it to prove the state default, without writing there)" — verified against `test_blank_env_values_fall_back_to_the_state_defaults`, which only resolves paths.
5. CHANGELOG bullet now names API docs, data-driven backup families, hermetic tests, browser artifact.
6. `docs/code-review-remediation-plan.md`: new tracked "Verification evidence and rulings" section with measured output plus the accepted stamp-knowledge, commit-atomicity and conditional deferrals.
7. `setUp` in `tests/test_board.py` already has a real docstring (AST: line 48, first statement) — left unchanged.

**Tests**
- `make check`: `Ran 313 tests in 31.270s OK (skipped=2)` + bridge `Ran 27 tests in 1.348s OK` (base `9d5d11c` is 311; the two new guards make 313 — the doc records 313/27 with that explanation, not 311)
- Fresh clone of `fb6bbd2`: `313 / 27 OK (skipped=2)`
- Browser smoke with `T3_CHROME` against a board served by this worktree on temp state: `OK: 9 checks passed.` at 390/768/1440 (board 7 cols/2 cards, report 959 chars/5 tabs, brain note+graph); no console/CSP errors, so the nonce reset ran under a real browser

**Report:** `/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/code-review-remediation-plan/final-minor-fix-report.md`

Skills: none loaded (bounded minor-fix pass; no subagents, no worktree change).


## Links

- Back to [[t3-workflow Index]]
