---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3A452264c6-4380-4a1a-8299-05e1182c2f11"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-03T13:30:59.900Z"
provider: "pi"
created: "2026-12-03T13:26:23.324Z"
updated: "2026-12-10T13:31:06.599Z"
source: "t3"
generated: true
---

# Code review — Spec axis

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-03 13:26 · user

Act as the review sub-agent for this task.

You are the Spec reviewer for a two-axis code review. Read-only; do not mutate the tree, index, HEAD, or branch. Do not spawn subagents.

Fixed point: main = df9d92a0bb60580bddcf16cf4f5b50d9cb021315
HEAD: 035fb59da6244f99145919c1021dcd8475789044
Diff command: `git diff df9d92a...HEAD` (three-dot)
Commits: `git log --oneline df9d92a..HEAD`
Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening

Spec source: no issue tracker entry exists; the originating spec is:
- docs/production-readiness-implementation-plan.md (binding plan, including its explicit “Deferred with rulings” section)
- docs/production-readiness-research.md (the evidence and priority source)
Read both before judging. The user also said “implement all recommendations”; the plan records which items are deferred and why.

Report: (a) requirements the spec asked for that are missing or partial; (b) behaviour in the diff that wasn't asked for (scope creep); (c) requirements that look implemented but where the implementation looks wrong. Quote the spec line for each finding. Explicitly distinguish “plan says deferred by ruling” from a missing plan requirement. Under 400 words.

### 2026-12-03 13:26 · assistant

I'll start by reading the spec documents and the diff.

### 2026-12-03 13:30 · assistant

**Skills used:** none loaded (spec-coverage reading only). Focused suites pass: `python3 -m unittest tests.test_board tests.test_backup tests.test_docs` → 131 tests, OK.

**Deferred by ruling — not findings.** History rewrite/force-push, browser E2E, test-discovery approval, PDF modal/JS split/persistent limiter: absent as the plan's "Deferred with rulings" says, and `docs/public-release.md` records the owner gate.

**(a) Missing or partial (not ruled deferred)**
1. Research §3.11 P2: "run the command under `systemd-run --scope` with `MemoryMax`/`CPUQuota`, or at least document the host-wide impact." No task, no ruling — contradicting the plan's "Conditional/P3 items are recorded as rulings ... not silently dropped."
2. Research §3.8: "`audit.jsonl` is append-only and has no rotation ... add a size-based rotation if the host is long-lived." Task 4 shipped metrics only; rotation is neither done nor ruled.
3. Research §3.7: "The actions are pinned to moving major tags (`checkout@v4`, `setup-python@v5`) rather than commit SHAs; pinning is a smaller supply-chain improvement." Task 5 explicitly covers only `permissions`/`timeout-minutes`; SHA pinning is silently dropped.
4. Task 5: "Add a `test_docs.py` assertion that the research/plan files are tracked-able." `tests/test_docs.py:84` only does `is_file()` plus a README link, so an untracked file passes despite the message "must be committed, not untracked".
5. Task 6: "Run ... a manual browser smoke (board, report dialog, attachment dialog, 390/1440 widths) before committing." No artifact; unverifiable.

**(b) Unrequested behaviour**
- `035fb59`: `style-src 'self' 'nonce-…'` per Task 6 now also carries `'sha256-pgv…'`. Justified (Cytoscape injects its own `<style>`; hash verified against the vendored build), but it is a new CSP source the plan did not authorise.
- `e8bdc09`: nonces `/api/report/<id>` HTML and `/static/*.html`; Task 6 said only "In `_page`, add the response nonce to the `<style>` tag."
- `1bf55dc`: `explicit_path` blank rejection, offsite≠out guard, non-object JSON `400`, `tickets` now `sum(summary.values())`, unified `POST /healthz` — none requested, and two unrelated changes in one commit ("one logical change per commit").
- `2965516`: blank env-as-unset, `T3_BACKUPS_DIR`, and pruning the offsite directory.
- `490ec13`: restore moved aside to `$KEEP`; the plan only asked to "document that attachments and audit are now part of the snapshot."
- `docs/verification-assumptions.md` §3.1 rewrote the recommendation block beyond "replace the 'not implemented' paragraph".

**(c) Looks implemented, looks wrong**
- `tickets/backup.py::_prune(offsite_dir, …)` deletes `reports-*`/`attachments-*`/`tickets-*` entries in the second directory. Task 2 only promised "It is a copy, not a move; failure is a hard error" and "never deleting the snapshot just written or unrelated files."
- Task 3 said "keep the current empty-body behavior (`{}`) for routes that allow it", yet a POST with no `Content-Length` is now `400`; the old `Content-Length` default of 0 is gone. Disclosed in `docs/api.md`, but the plan's two lines conflict.
- `POST /healthz` survives as an undocumented tokenless route (`docs/api.md` documents GET only).


## Links

- Back to [[t3-workflow Index]]
