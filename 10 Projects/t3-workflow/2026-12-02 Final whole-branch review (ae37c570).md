---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A6f4bd00b-3148-43d1-abc9-ed72bf5b56cc%3Adelegate-task%3Aae37c570-7e5a-4356-9300-24f5bd8972f1"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-02T01:10:35.987Z"
provider: "pi"
created: "2026-12-02T01:05:43.014Z"
updated: "2026-12-09T01:11:31.786Z"
source: "t3"
generated: true
---

# Final whole-branch review

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-02 01:05 · user

Act as the review sub-agent for this task.

You are a senior code reviewer performing the final whole-branch review for the production-readiness hardening branch. Read-only; no mutations; no subagents.

## What was implemented
Six tasks on branch hardening/production-readiness:
1. MIT LICENSE, SECURITY.md, README license links.
2. Durable backup snapshots: attachments + audit + offsite + restore tests.
3. Board JSON body bounds (1 MB/413/400), socket timeout, single-flight watcher runs.
4. `/healthz` ages and Prometheus `/metrics`.
5. CI read-only permissions/timeout; docs accuracy (security, verification assumptions, api); public-release runbook; research/plan committed.
6. Strict style CSP: no style `unsafe-inline`; all `<script>`/`<style>` nonced, including served guide and report HTML.

## Requirements / plan
Read:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/docs/production-readiness-implementation-plan.md
and the source research note:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/docs/production-readiness-research.md

Ledger with deferred minors/parked items:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/progress.md

## Diff
Base: df9d92a0bb60580bddcf16cf4f5b50d9cb021315
Head: e8bdc09253423bbdfb90e571483710315d12253a
Diff package (read once, 8 commits):
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/review-df9d92a..e8bdc09.diff

## Constraints
Python 3.12 stdlib only; no new deps/build; security headers preserved; board remains single-user tailnet; `make check` green; docs English; no force-push/history rewrite executed.

## Check
Plan alignment, correctness, security, backup/restore, failure modes, CSP/nonce edge cases, metrics privacy/determinism, tests, docs/CI accuracy. Triage the deferred minors/parked items: which must be fixed before merge? Include the "Declined to judge" list required by the template.

## Output
Strengths; Issues (Critical/Important/Minor with file:line and why); Recommendations; Assessment (Ready to merge? Yes/No/With fixes; reasoning). Under 700 words. Do not re-run the full suite; the ledger/report carries test evidence; run only a focused check if a specific doubt requires it.

### 2026-12-02 01:05 · assistant

I'll start by reading the requirements, ledger, and diff package.

### 2026-12-02 01:10 · assistant

### Strengths
- Body bounds are enforced **before** reading (`board/server.py:652-680`), and the test advertises 1 MB+1 with no body — proving no allocation (`tests/test_board.py:1045`).
- Single-flight watcher runs use a class-level lock with `finally` release, tested both for the 409 and for "lock held during the run" (`board/server.py:1039-1064`).
- `/healthz` and `/metrics` share one serialization path, escape labels, parse the snapshot stamp as UTC instead of host-local, and clamp negatives (`board/server.py:333-420`).
- Backup is one stamp for four families, prunes per family while protecting the just-written snapshot and strangers, and has a real drill (ledger task-2 report: restored DB, 12 reports, 5 177 audit bytes, 0 missing attachments).
- CSP work is complete and verified: every HTML exit path nonces (`board/server.py:594,705,953,960`), `report_html` emits no `style=` attributes, and `brain.js` only touches CSSOM properties (`.style.`), which strict `style-src` does not block. Focused run at `e8bdc09`: 8 tests OK (CSP ×3, 413, watcher 409, metrics, healthz, CI doc).
- Docs are honest: the audit path was corrected to `~/.local/state/t3-bridge/audit.jsonl`, which matches `bridge/t3_bridge.py:57`.

### Issues

#### Critical
None.

#### Important
1. **The documented restore destroys post-snapshot evidence** — `docs/operations.md:136-140`. The DB is moved to `.before-restore`, but `reports/`, `attachments/` are `rm -rf`'d and `audit.jsonl` is overwritten, so everything written between snapshot and restore is gone with no copy. That contradicts the project's own "reports are evidence / deletion never destroys evidence" invariant. Fix: `mv` all four current pieces to `*.before-restore` before copying.
2. **`--reports ""` still snapshots the working directory** — `tickets/cli.py:140-142`, `tickets/backup.py:71`. Commit 6170cb4 closed the blank-**env** hole; the CLI flag is the same class and is unguarded, so `Path("")` → `.` can silently copy the CWD (and whatever private files it holds) into an offsite backup. Route the three flags through the same blank-rejecting helper.
3. **`POST /healthz` is dead code with the pre-branch payload** — `board/server.py:1169-1176`. One path, two shapes; a monitor that posts gets no ages. Delete the branch (or extract one builder and call it from both verbs).

#### Minor
- `board/server.py:326`: `int(data.get("interval"))` sits outside the try, so one malformed `watcher.json` 500s both `/healthz` and `/metrics`. Move it inside the guard.
- `docs/operations.md:106-110` advertises `T3_AUDIT_PATH`, but nothing writes it (the bridge hardcodes its path), so a snapshot can omit audit silently. Say the bridge does not honor it, or drop it.
- `tickets/backup.py:83`: `reports-*` also matches legacy `reports-HHMMSS`, which sorts as "newer" than full stamps during the migration window.
- `tests/test_backup.py:381` asserts a traceback, enshrining it instead of a clean CLI error.
- `docs/security-hardening-plan.md:10-11,42` still says to keep `style-src 'unsafe-inline'`; add a one-line superseded note.

### Declined to judge
- History rewrite/force-push: owner-gated by design, not executed.
- Browser E2E in CI, auto test-discovery approval, PDF modal, JS split, persistent limiter: recorded rulings/P3.
- `/metrics` and `/healthz` being tailnet-open: matches the existing GET policy.
- Nonce reuse on HTTP/1.1 keep-alive JSON responses: harmless, no inline sink.
- Webhook/proxy timeouts vs a 600 s watcher run: pre-existing.
- The "157 refs" measurement and `docs/verification-assumptions.md` beyond §3.1.

### Recommendations
Fix the three Important items in one small commit (`fix(backup): never discard evidence on restore`, `fix(cli): reject blank snapshot sources`, `refactor(board): one health payload`). No deferred Minor blocks merge; take the `interval` guard and the `unsafe-inline` note along with them.

### Assessment
**Ready to merge: With fixes**

**Reasoning:** The hardening itself is sound and test

… (dipotong, 4295 karakter)


## Links

- Back to [[t3-workflow Index]]
