---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A9aaf9de5-4b2f-40fd-8338-1cda8dd8f005%3Adelegate-task%3Ac9cead1a-f382-48c0-9ad8-38db70a71c02"
project: "buktirilis"
status: "completed"
settled: true
settled_at: "2026-11-16T13:07:21.622Z"
provider: "pi"
created: "2026-11-16T13:04:44.535Z"
updated: "2026-11-23T13:07:50.001Z"
source: "t3"
generated: true
---

# Standards review — hardening diff

- Project: [[buktirilis Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-16 13:04 · user

Act as the review sub-agent for this task.

STANDARDS-axis code review only. Do not edit, do not run services, do not commit. Max 400 words.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/buktirilis
Fixed point: 6e11e9b. Diff: `git diff 6e11e9b...HEAD` (49 files, ~2120 insertions). Commits: 8575884, 13dc221.
Tooling already passes: ruff, format, mypy, pytest, tsc, Vite build, Playwright, axe, pip-audit, npm audit, Bandit, detect-secrets, Trivy. Skip tooling-enforced items.

Read in full: AGENTS.md, CLAUDE.md, .claude/CODING_STANDARDS.md, .claude/SECURITY_STANDARDS.md, docs/decisions.md, docs/deployment.md, docs/security-guardrails.md, docs/research/2026-11-16-pilot-hardening.md, docs/strix-contract.md.

Smell baseline (judgement calls; repo standard overrides): Mysterious Name; Duplicated Code; Feature Envy; Data Clumps; Primitive Obsession; Repeated Switches; Shotgun Surgery; Divergent Change; Speculative Generality; Message Chains; Middle Man; Refused Bequest.

Report (a) documented-standard violations with file+rule; (b) baseline smells with quoted hunk. Distinguish hard violations from judgement calls. Focus on the diff: evidence-decision migration/history, worker prerequisite probes, OpenAPI diff, active-only idempotency index, UI probe/plan panels, security guardrail files, tests.

### 2026-11-16 13:04 · assistant

I'll start by reading the required context files and inspecting the diff.

### 2026-11-16 13:07 · assistant

**Standards-axis review — `6e11e9b...HEAD` (8575884, 13dc221)**

### (a) Documented-standard violations

**Hard**
1. `backend/app/services/pipeline.py:75-79` — dead assignment; `selected` is computed twice, first result discarded. Violates CODING_STANDARDS "Prefer clarity over cleverness"; the surviving line also `str()`s a dict into `"{'name': ...}"` if a key is missing.
2. `backend/app/models.py:210` + `migrations/versions/e2f921369308_active_job_idempotency.py:24` — `text("state in ('queued','running','cancel_requested')")` re-declares `JobState` values inline at two sites. Violates "Domain constants live in `app/domain.py`; nobody re-declares status strings inline." Adding a state now needs 3 edits.
3. `pipeline.py:73` — `del settings  # reserved for future per-deployment probe controls`: unused parameter kept for a hypothetical. Violates "give each function one responsibility" / "keep comments accurate" (it documents an absence, not behavior).
4. `pipeline.py:104-108, 160-168` — `except Exception as exc: ... "detail": str(exc)[:200]` with no log call; the text reaches the client through `routers/runs.py:539` `prerequisite_probe`. Violates SECURITY_STANDARDS §1 "errors to clients are generic; details logged server-side" and CODING_STANDARDS "Never swallow errors… log enough safe context."
5. `web/src/pages/Report.tsx:1042-1058` — `data.methodology.release_plan as {...}` redeclares the payload shape inline in JSX. Violates "API client and types in `web/src/api.ts`" (`prerequisite_probe` was added there; `release_plan`/`openapi_diff` were not).
6. New patterns unrecorded: append-only `EvidenceDecision`, active-only idempotency index, OpenAPI-driven discovery. Violates "record new patterns and rationale in `state/DECISIONS_LOG.md` before spreading them." `docs/decisions.md` ADR-002 is the governing text and was not touched.

**Judgement**
7. `backend/Dockerfile:5-7`, `lab/Dockerfile:4-6`, `web/Dockerfile:10-12` — `apt-get -y upgrade` / `apk upgrade` in runtime stages make builds unreproducible, against SECURITY_STANDARDS §8/§9 "pinned, reproducible"; `USER 101` hardcodes a uid.
8. `backend/pyproject.toml:20` + `lab/Dockerfile:11` — `starlette==1.10.0` added as a *direct* dep to force a transitive pin, undocumented in DECISIONS_LOG (§8).
9. `backend/tests/test_pipeline.py:191-221` — only the failing-identity path is tested; the passing probe, fixture loop, and `expect.json_field` branches have none ("Every feature has tests").

### (b) Baseline smells (all judgement calls)

- **Duplicated Code** — identical surface fetch, `findings.py:427-430` and `652-655`: `for surface in db.execute(select(Surface).where(Surface.run_id == ...)).scalars()`.
- **Duplicated Code** — `"The affected route was not present in this run's surface inventory"` 3×, and it drifts: `findings.py:539` appends "absence is not evidence of a fix", `700` omits it.
- **Duplicated Code** — `findings.py:532/537`: the condition `item.route_absent and item.state.outcome == VerificationOutcome.AWAITING_RETEST` is evaluated twice for one decision.
- **Divergent Change** — `probe_prerequisites` (~150 lines) mixes identity probing, fixture probing, plan introspection, result assembly; `releases.build_release_plan` now also owns OpenAPI diffing and rationale text (3 reasons to change).
- **Primitive Obsession** — operation keys are `"GET /api/x"` strings, re-split in `releases.py:144-155` (`key.split(" ", 1)[0]`); `_route_present` (`findings.py:420-422`) tests substring containment, so `/api/user` matches scope `/api/users-admin`.
- **Repeated Switches** — `eligibility()` gained a third implicit policy: `if finding.retest_method == RetestMethod.PENDING_EVIDENCE_REVIEW.value: return RetestMethod.GUIDED.value`, silently rewriting a stored method.
- **Shotgun Surgery** — `openapi_diff`'s empty shape (`available/reason/added/changed/removed`) is spelled out 3× in `releases.py`.

**Counts:** 6 hard, 3 judgement standard breaches, 7 smells. Worst: #4 (exception text to client,

… (dipotong, 4011 karakter)


## Links

- Back to [[buktirilis Index]]
