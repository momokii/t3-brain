---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A7351dadf-ea52-40ce-bc78-dfece90c5dd7%3Adelegate-task%3A67c37404-64ea-41f9-aa06-5698943519d3"
project: "buktirilis"
status: "completed"
settled: true
settled_at: "2026-11-15T02:18:08.060Z"
provider: "pi"
created: "2026-11-15T02:11:15.295Z"
updated: "2026-11-22T02:18:50.981Z"
source: "t3"
generated: true
---

# Standards review — BuktiRilis full implementation

- Project: [[buktirilis Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-15 02:11 · user

Act as the review sub-agent for this task.

You are the STANDARDS axis of a code review. Do not modify any file, do not run services, do not commit. Report only.

Repository: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/buktirilis

Fixed point: the empty tree 4b825dc642cb6eb9a060e54bf8d69288fbee4904.
Diff: `git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904..HEAD` (136 files, ~33.5k insertions).
Commits: a0eeedb, 0b9d286, 27fedbe, ca9abd7, 8c1de93, 2b90d05, 6a00f17.
Ignore lockfiles, generated screenshots, package-lock, uv.lock, and migrations' mechanical DDL. Tooling already passes (ruff, ruff format, mypy, tsc, npm build, Playwright, axe); skip anything tooling enforces.

Read these standards sources in full before reviewing:
- AGENTS.md
- CLAUDE.md
- .claude/CODING_STANDARDS.md
- .claude/SECURITY_STANDARDS.md
- docs/decisions.md
- docs/deployment.md
- docs/strix-contract.md

Smell baseline (always applies; repo standard overrides; every smell is a judgement call):
- Mysterious Name — name doesn't reveal what it does/holds → rename.
- Duplicated Code — same logic shape in multiple hunks/files → extract shared shape.
- Feature Envy — method reaches into another object's data more than its own → move method.
- Data Clumps — same fields/params travel together → bundle into a type.
- Primitive Obsession — primitive/string standing in for a domain concept → small type.
- Repeated Switches — same switch/if-cascade on the same type recurs → polymorphism or one shared map.
- Shotgun Surgery — one logical change forces scattered edits across many files → gather module.
- Divergent Change — one file edited for several unrelated reasons → split.
- Speculative Generality — abstraction/params/hooks for needs the spec doesn't have → delete.
- Message Chains — long a.b().c().d() navigation → hide behind one method.
- Middle Man — class/function mostly delegates → cut it.
- Refused Bequest — subclass/implementer ignores most inherited behavior → composition.

Brief: Report — per file/hunk where relevant — (a) every place the diff violates a documented standard: cite the standard file + rule; and (b) any baseline smell you spot: name it and quote the hunk. Distinguish hard violations from judgement calls — documented-standard breaches can be hard, but baseline smells are always judgement calls, and a documented repo standard overrides the baseline. Focus on backend/app, backend/tests, web/src, web/e2e, compose.yaml, Makefile, scripts/. Under 400 words.

### 2026-11-15 02:17 · assistant

## Standards review — 4b825dc..HEAD

**Hard: documented-standard breaches**

1. **Inline domain status strings** — `CODING_STANDARDS.md` §BuktiRilis: "Domain constants live in `app/domain.py`; nobody re-declares status strings inline." Violated widely: `backend/app/worker.py:41,78-93`; `services/queue.py:25,32,76,89,98,114,172`; `services/pipeline.py:149,174,215,221-233`; `services/strix_adapter.py:61-68,367-413`; `routers/system.py:54`; `models.py:219,262,271,294,340-342,525`. Respective `StrEnum`s (`JobState`, `RunStatus`, `EvidenceStatus`, `RetestMethod`) exist and are bypassed.
2. **Routers own behaviour** — same §: "routers validate HTTP input and delegate." `routers/projects.py:195-231` derives slugs, validates targets, builds `TargetConfig`+`AuditEvent`, commits; `routers/findings.py:445-467` builds audit rows and commits; `routers/runs.py:74-101` assembles report views. Services exist for each.
3. **Internal detail in client errors** — `CODING_STANDARDS.md` §Error Handling: "Return generic errors to users." `routers/runs.py:135,183`: `raise HTTPException(422, detail=str(exc))` on internal `KeyError`.
4. **Cleverness over clarity** — `CODING_STANDARDS.md` §Principles: `worker.py:86,93` `__import__("app.models").models.utcnow()`; `cli.py:115-116` `__import__("datetime")`; `services/lab_seed.py:169` `__import__("hashlib")`.
5. **compose.yaml fails open** — `SECURITY_STANDARDS.md` §3/§4: `POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-buktirilis-dev-only}` while `APP_ENV: ${APP_ENV:-production}`. Missing secret silently yields a known DB password instead of failing startup.
6. **Makefile:98-107 `deploy`** — `SECURITY_STANDARDS.md` §9 ("seed tools absent or disabled in production") + `docs/deployment.md` §1 (`DEMO_SEED_ENABLED=false`): target hardcodes `--profile demo` and `seed-demo` unconditionally.
7. **scripts/verify-isolation.sh:56-68** — claimed check 3 ("out-of-scope redirect is not followed", `docs/deployment.md` §3) cannot fail: the script follows redirects itself with `curl -L` and only greps `evil.example.test`; any 3xx is printed as PASS. Also `curl -fsS` on denied endpoints (line 44) counts 401/403 as "unreachable" — false pass.

**Judgement: baseline smells**

- **Duplicated Code** — `_severity_rank` copied verbatim: `serializers.py:461`, `services/releases.py:44`, `services/findings.py:131`. Ownership helper likewise: `_run_or_404` (`runs.py:66`, `exports.py:30`), `_finding_or_404`/`_build_or_404` (`findings.py:101,108`) beside 24 inline `project_id != access.project.id` checks — one security check, many shapes.
- **Duplicated Code / Shotgun Surgery** — `AuditEvent(...)` constructed 36×; `ip_hash` set only in `auth.py`/`admin.py` (10), absent in `findings.py`/`projects.py`. Adding a field means 36 edits.
- **Duplicated Code** — uvicorn flags in `compose.yaml:41` and `backend/Dockerfile:26` (`--forwarded-allow-ips "*"`); the `*` also makes per-IP login limits spoofable (`SECURITY_STANDARDS.md` §10).
- **Primitive Obsession** — `web/src/api.ts` flattens backend enums to `status: string`, `kind: string`, `mode: string`; `ui.tsx:126` re-maps them by loose key.
- **Fail-open default** — `web/src/auth.tsx:39` `webBootstrapAllowed = useState(true)` shows bootstrap UI before the server gate answers (`SECURITY_STANDARDS.md` §4).
- **Non-deterministic fixtures** — `web/e2e/buktirilis.spec.ts:15-30` reads `../var/demo-credentials.txt` and depends on shared seeded state mutated across ordered tests (`CODING_STANDARDS.md` §Testing).
- **Naive time** — `backend/tests/test_api.py:32` `datetime.now()` vs `datetime.now(UTC)` elsewhere.

Skills: none loaded; standards docs used instead.


## Links

- Back to [[buktirilis Index]]
