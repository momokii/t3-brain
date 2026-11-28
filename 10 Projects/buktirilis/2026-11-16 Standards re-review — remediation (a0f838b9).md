---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A6567101a-3d95-4dc6-af5c-0b1881c4c60d%3Adelegate-task%3Aa0f838b9-797f-4783-83b3-1b7ea2ef7d77"
project: "buktirilis"
status: "completed"
settled: true
settled_at: "2026-11-16T15:12:53.105Z"
provider: "pi"
created: "2026-11-16T15:10:27.797Z"
updated: "2026-11-23T15:13:04.168Z"
source: "t3"
generated: true
---

# Standards re-review — remediation

- Project: [[buktirilis Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-16 15:10 · user

Act as the review sub-agent for this task.

STANDARDS-axis code review only. Do not edit, run services, or commit. Max 400 words.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/buktirilis
Fixed point: 6e11e9b. Diff: `git diff 6e11e9b...HEAD` (52 files, ~2538 insertions). Commits: 8575884, 13dc221, df9d798, 83ead86.
Tooling passes: ruff, format, mypy, pytest, tsc, Vite build, Playwright, axe, pip-audit, npm audit, Bandit, detect-secrets, Trivy. Skip tooling-enforced items.

Read: AGENTS.md, CLAUDE.md, .claude/CODING_STANDARDS.md, .claude/SECURITY_STANDARDS.md, docs/decisions.md, docs/deployment.md, docs/security-guardrails.md, docs/research/2026-11-16-pilot-hardening.md, docs/strix-contract.md.

Smell baseline (judgement; repo overrides): Mysterious Name; Duplicated Code; Feature Envy; Data Clumps; Primitive Obsession; Repeated Switches; Shotgun Surgery; Divergent Change; Speculative Generality; Message Chains; Middle Man; Refused Bequest.

Report (a) documented-standard violations with file+rule; (b) baseline smells with quoted hunk. Distinguish hard violations from judgement calls. Focus on the latest remediation diff: worker probes, evidence decisions, route matching, operator routes, active-only idempotency, migrations, UI plan panels, security guardrails, tests. State explicitly whether prior-review hard findings are resolved.

### 2026-11-16 15:10 · assistant

I'll start by loading the required project context and the diff.

### 2026-11-16 15:12 · assistant

## Standards review — `6e11e9b...HEAD` (standards axis only)

### (a) Documented-standard violations

**Hard**

1. `backend/app/services/runs.py:165` — `normalise_discovery_routes()` is defined and **never called** (repo-wide grep: definition only). `routers/runs.py:51,64` declares `discovery_routes: list[str] = []` with no length/format bounds. Violates SECURITY_STANDARDS §5 ("type/length/size limits, allow-lists") and CODING_STANDARDS §Testing ("malformed, oversized input"). `PreflightRequest.discovery_routes` (`runs.py:64`) is accepted and silently dropped.
2. Unvalidated route text reaches the engine instruction file: `pipeline.py` builds `focus_routes` → `strix_adapter.py:193` writes `f"- {route}"` verbatim. `write_instruction`'s docstring ("Trusted, worker-authored") and `docs/strix-contract.md:34` ("profile focus and approved origins only") are now false — CODING_STANDARDS §Documentation ("Update affected contracts"). Newline-bearing values inject lines into the instruction file.
3. `web/src/pages/Report.tsx:1046` — `const plan = data.methodology.release_plan as {…}` re-declares the plan shape locally instead of `web/src/api.ts`; violates CODING_STANDARDS Frontend ("API client and types in `web/src/api.ts`"). Inner `(() => { … })()` block is ~170 lines.
4. `docs/progress.md` #15 claims the API "accept[s] relative routes" — inaccurate; only the wizard restricts them.

**Judgement** — `models.py:216` inlines `text("state in ('queued','running','cancel_requested')")` against "Domain constants live in `app/domain.py`; nobody re-declares status strings inline" (SQL literal, partly unavoidable). `migrations/fd9dae61da04` downgrade is `pass` with an unused `import sqlalchemy as sa`, and `# pragma: allowlist secret` appears on revision ids in that file only.

### (b) Baseline smells (quoted)

- **Duplicated Code** — `findings.py`: `SURFACE_ABSENT_REASON` exists, yet `comparison_findings` re-spells it: `"reason": ("The affected route was not present in this run's surface inventory." if route_absent else "Not tested on this build")`. Also `finding_row` repeats the same `item.route_absent and …AWAITING_RETEST` ternary twice (reason_code, reason).
- **Duplicated Code / Divergent size** — `probe_prerequisites` (~200 lines, two responsibilities) repeats a 16-line policy-rejection block verbatim for identities and fixtures.
- **Primitive Obsession / Data Clumps** — `str(entry.get("name"))` yields the literal account `"None"`; `run_surface_routes` discards `Surface.methods`, so `_route_present` treats `POST /x` findings as present when only `GET /x` was seen. `releases.py` parses `key.split(" ", 1)` in two comprehensions.
- **Duplicated work** — `comparison_findings` calls `state_for_build` again for rows already built by `build_run_view`.

### Prior-review hard findings

Resolved: fixture probes, blocked scenarios, segment matching, probe error handling, backfill timestamp correction, active-only idempotency. **Not resolved:** operator routes "end to end" — validation dead, preflight field ignored, contract docs stale, no boundary tests.

Skills: none required (review-only).


## Links

- Back to [[buktirilis Index]]
