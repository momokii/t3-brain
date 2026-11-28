---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A7351dadf-ea52-40ce-bc78-dfece90c5dd7%3Adelegate-task%3A35aa5a2d-b03e-42fd-baeb-dda57000fef2"
project: "buktirilis"
status: "completed"
settled: true
settled_at: "2026-11-15T02:25:46.691Z"
provider: "pi"
created: "2026-11-15T02:16:59.828Z"
updated: "2026-11-22T02:25:51.171Z"
source: "t3"
generated: true
---

# Standards review retry

- Project: [[buktirilis Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-15 02:16 · user

Act as the review sub-agent for this task.

STANDARDS-only code review. Do not edit files, run services, or commit. Report under 400 words.

Repository: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/buktirilis
Diff from empty tree: `git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904..HEAD` (136 files). Commits: a0eeedb, 0b9d286, 27fedbe, ca9abd7, 8c1de93, 2b90d05, 6a00f17.
Tooling passes (ruff, mypy, tsc, Playwright, axe): skip tooling-enforced items. Ignore lockfiles/generated screenshots/migrations DDL.

Read in full: AGENTS.md, CLAUDE.md, .claude/CODING_STANDARDS.md, .claude/SECURITY_STANDARDS.md, docs/decisions.md, docs/deployment.md, docs/strix-contract.md.

Smell baseline (judgement calls; repo standard overrides; skip tooling-enforced): Mysterious Name; Duplicated Code; Feature Envy; Data Clumps; Primitive Obsession; Repeated Switches; Shotgun Surgery; Divergent Change; Speculative Generality; Message Chains; Middle Man; Refused Bequest.

Report (a) documented-standard violations with file+rule, (b) baseline smells with quoted hunk, distinguishing hard violations from judgement calls. Focus backend/app, backend/tests, web/src, web/e2e, compose.yaml, Makefile, scripts/.

### 2026-11-15 02:17 · assistant

I'll start by reading the required context files.

### 2026-11-15 02:25 · assistant

## A. Documented-standard violations (hard)

**`app/domain.py` is the sole home for constants — violated throughout.**
- `worker.py:41` `job.state == "running"`; `:78` `{"succeeded","failed","canceled","interrupted"}`
- `services/queue.py:25,50,97,174-175`; `services/findings.py:217` (`"completed"`), `:506` (`"approved"`)
- `routers/runs.py:410` `evidence_status == "needs_validation"`, `:412` `== "awaiting_retest"`, `:418` `{"guided","pending_evidence_review"}`
- Enums re-declared as regexes instead of `domain` types: `routers/findings.py:62,67,77,85`, `routers/runs.py:46,58`, `routers/exports.py:24-25`
- Run-limit keys defined 4×, with divergent values: `routers/projects.py:134-141`, `services/runs.py:48-54` (`max_runtime_seconds: 3600`), `lab_seed.py:334-338` (`1800`), magic defaults `pipeline.py:326,450`
- Undeclared audit action `"retest.recipe_created"` (`routers/findings.py:311`) absent from `AuditAction`

**“Services own behavior; routers validate input and delegate.”**
- `routers/runs.py:294 _filtered_rows` — filter/sort semantics in the router; `:149 _expected_checks`; `:404-478 report_overview` aggregation
- `routers/projects.py:105 _validate_target` re-implements target-policy validation owned by `services/policy.py` (origin matching, path rules, limit allow-list)

**“Prefix booleans with is/has/should/can.”** `models.py:61 succeeded`, `:166 identity_observed`, `:272 coverage_complete`, `:400 tested`; `routers/findings.py:98 approve`; `services/runs.py:195 unauthenticated`; `strix_adapter.py:50-53 timed_out/canceled/cleanup_confirmed`.

**“Log enough context (operation, error class…).”** `worker.py:41-46`: `except Exception: logger.warning("heartbeat failed for job %s", job_id)` — no `exc_info`, error class discarded.

**“One responsibility per function.”** `pipeline.py:207 execute_run` = 451 lines; `replays.py:333 evaluate_recipe` = 434.

**Security §10 / §5:** `compose.yaml:41` `--forwarded-allow-ips='*'` trusts any client `X-Forwarded-For`, defeating the per-IP login rate limit.

**Security §9:** `compose.yaml` `worker`/`web` declare `depends_on: {api: {condition: service_healthy}}` but `api` defines no healthcheck; `api` sets `read_only: false` explicitly. `make deploy` always writes `--profile demo` + `seed-demo` regardless of `APP_ENV`, contradicting `deployment.md §1` and the file's own “Never enable this in a real pilot”.

**Access-check duplication (security-relevant):** `_run_or_404` verbatim in `routers/exports.py:30` and `routers/runs.py:66`.

## B. Baseline smells (judgement)

- **Duplicated Code:** 36 `AuditEvent(...)`/`db.add`/`db.commit` blocks (findings 9, projects 9) with no audit helper.
- **Repeated Switches:** `ui.tsx:84-172` — four badges are the same `Record<string,[tone,label]>` lookup; `Report.tsx:285,442` duplicates severity order.
- **Speculative Generality:** `_expected_checks(build, profile, depth)` ignores `build`/`depth` and silently omits `plan_coverage`’s `evidence-review` exclusion — preview and denominator can disagree.
- **Mysterious Name:** `api.ts:491 reduceDetail` (exported, unused, asserts object-ness); `worker.py:87` `__import__("app.models").models.utcnow()`.
- **Feature Envy:** routers build response dicts that `app/serializers.py` exists to own.

No files edited; tooling checks skipped per brief.


## Links

- Back to [[buktirilis Index]]
