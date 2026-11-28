---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A6567101a-3d95-4dc6-af5c-0b1881c4c60d%3Adelegate-task%3A08481010-7f3c-4f49-bb42-33de5ae0770b"
project: "buktirilis"
status: "completed"
settled: true
settled_at: "2026-11-16T15:12:53.557Z"
provider: "pi"
created: "2026-11-16T15:10:27.738Z"
updated: "2026-11-23T15:13:04.162Z"
source: "t3"
generated: true
---

# Spec re-review — readiness and backlog

- Project: [[buktirilis Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-16 15:10 · user

Act as the review sub-agent for this task.

SPEC-axis code review only. Do not edit, run services, or commit. Max 400 words.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/buktirilis
Fixed point: 6e11e9b. Diff: `git diff 6e11e9b...HEAD` (52 files, ~2538 insertions). Commits: 8575884, 13dc221, df9d798, 83ead86.
Spec (read in full): /home/kelanach/.t3/userdata/attachments/f3add040-2385-4f36-b457-4d73d5c0cf16-44a0e601-0658-4c60-a918-387ea8f18c54-txt.txt

Verify the claim "no code-side backlog remains, ready to test" after this remediation diff. Inspect backend/app/services/{pipeline,releases,runs,findings,retests}.py, routers, migrations, tests, web/src/pages/{Runs,Report,Finding}.tsx, web/e2e, docs/progress.md, docs/security-guardrails.md, .github/workflows/ci.yml.

Report: (a) remaining missing/partial requirements; (b) unrequested scope creep; (c) implemented-looking-but-wrong items or unsupported doc claims. Distinguish code gaps from external prerequisites (live Strix, isolation, model credentials, remote CI). Specifically check: operator routes, baseline fixtures, blocked scenarios, evidence backfill/history, route matching, idempotency, guided reviewer editing, retention/backups, and whether "no backlog" is defensible.

### 2026-11-16 15:10 · assistant

I'll start by reading the spec and required project context, then examine the diff.

### 2026-11-16 15:12 · assistant

**Verdict: "no code-side backlog" is not defensible** — three real gaps, several overclaims. Positives first: 95 backend tests confirmed, route segment/template matching + tests, prerequisite probe, OpenAPI diff, CI content, and truncation of raw exceptions are all genuinely implemented.

**(a) Missing / partial**
1. **Retention settings** — spec (§Deployment) requires retention settings for evidence; zero occurrences in code or docs. Only backups/restore exist (`docs/deployment.md` §2, pre-diff).
2. **Reviewer recipe editing** — spec §Guided: "let an authorized reviewer improve the recipe". `docs/progress.md` admits it's absent, yet the same file asserts "no code-side backlog items remain". Self-contradictory.
3. **Blocked-scenario choice** — worker hard-fails the run in preflight regardless of `accept_reduced_scope`; no reduced-scope approval path post-probe. Fail-closed satisfies the acceptance row, but the "explicit choice" flow is partial.
4. **Discovery routes absent from preflight preview** — `PreflightRequest.discovery_routes` is accepted but never forwarded to `preflight()` (no such parameter).

**(b) Scope creep**
Baseline fixture probing of *every* approved project recipe when no release plan exists (`pipeline.py` item 16) exceeds "required fixtures for selected scenarios" and can fail a baseline over unrelated recipes. `.secrets.baseline`, CI, Trivy are covered by approved TASK-002, not creep.

**(c) Implemented-looking-but-wrong / unsupported claims**
1. **Route validation is dead code.** `normalise_discovery_routes` (`runs.py:165`) has no caller; `routers/runs.py:199` passes raw input to `scope_snapshot`. Absolute URLs, `..`, and newline/injection text are accepted, persisted, shown in the UI, and written into the live Strix instruction as `- {route}` bullets. `progress.md` #15 ("accept relative routes") is false.
2. **Export history leak.** `exports.py` `_finding_snapshot` selects *all* `EvidenceDecision` rows with no `run.completed_at` bound while `evidence_status` is as-of — a historical snapshot pairs an old status with later decisions. Observations/attempts at line 151 *are* cutoff; this isn't.
3. **`web/src/api.ts`** declares `ReportFinding.evidence_decisions` as required; backend `finding_row` never emits it.
4. `progress.md` calls decisions "append-only", yet `fd9dae61da04` UPDATEs backfilled rows and its downgrade is a silent `pass`.
5. `docs/security-guardrails.md` claims "11 reviewed false positives"; the baseline holds 20 findings over 12 files.
6. Idempotency narrowed to active states — resubmission after terminal now creates a duplicate run (test asserts it); duplicate protection only holds while a job is live, and this isn't documented.

**External prerequisites, correctly labelled:** live Strix, three isolation probes, model credentials, remote CI, Trivy DB, TLS/Secure cookies.


## Links

- Back to [[buktirilis Index]]
