---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A7351dadf-ea52-40ce-bc78-dfece90c5dd7%3Adelegate-task%3Af6365ac1-8834-4157-9976-3242d46d19bf"
project: "buktirilis"
status: "completed"
settled: true
settled_at: "2026-11-15T02:35:39.839Z"
provider: "pi"
created: "2026-11-15T02:16:59.879Z"
updated: "2026-11-22T02:35:56.645Z"
source: "t3"
generated: true
---

# Spec review retry

- Project: [[buktirilis Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-15 02:16 · user

Act as the review sub-agent for this task.

SPEC-only code review. Do not edit files, run services, or commit. Report under 400 words.

Repository: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/buktirilis
Diff from empty tree: `git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904..HEAD` (136 files). Commits: a0eeedb, 0b9d286, 27fedbe, ca9abd7, 8c1de93, 2b90d05, 6a00f17.

Spec (read in full): /home/kelanach/.t3/userdata/attachments/f3add040-2385-4f36-b457-4d73d5c0cf16-44a0e601-0658-4c60-a918-387ea8f18c54-txt.txt
Priority: Section 8 acceptance paths. Verify doc claims in docs/progress.md rather than trusting them. Inspect backend/app/routers, backend/app/services, backend/tests, web/src, web/e2e, compose.yaml, lab.

Report: (a) missing/partial spec requirements, (b) unrequested scope creep, (c) implemented-looking requirements that are wrong or whose documented claim is unsupported. Quote the spec line and cite files/routes/services. Assess roles, demo/live boundary, retest semantics, comparison, Release Scan, evidence/redaction, exports, access isolation, reliability, mobile/a11y, deployment/isolation, and backlog completeness/blockers.

### 2026-11-15 02:17 · assistant

I'll start by reading the spec and the project's required context files.

### 2026-11-15 02:35 · assistant

## SPEC review — BuktiRilis

**(a) Missing / partial**

- **Operator-attested build can never run.** Spec: *"An operator must explicitly attest to the deployed build when it cannot be observed."* `identity_attestation` (`services/retests.py:478`) records the expectation, but `pipeline.probe_build_identity` + `if not identity["matches"]` (~`services/pipeline.py:270-300`) hard-fails the run whenever `/api/meta` is absent. Preflight even prints "operator-attested", then the worker rejects it.
- **Release Scan discovery inputs incomplete.** Spec: *"Use explicit operator-selected routes … and a comparison of OpenAPI operations."* `RunRequest` (`routers/runs.py:38`) has no route/focus field; discovery only uses the current build's spec or profile defaults (`surface_inventory`). No added/changed-operation detection feeds discovery. `discovery_decision` (`services/releases.py`) also never reports "scope unchanged, no eligible candidates".
- **Filtered exports ignore most filters.** `_include` (`services/exports.py:278`) honours only `severity`, while the UI/API expose outcome, method, surface, query. A snapshot is still labelled `filtered`.
- **Coverage denominator** is `len(all rows)` (`services/findings.py:coverage_counts`), including engine gaps and verify-known pending rows, yet labelled "planned checks" — spec: *"Use a denominator only for a defined set of planned checks."*

**(b) Scope creep**

None material. The tailnet demo deployment is within §8's single-host requirement.

**(c) Implemented-looking but wrong / unsupported claims**

- **Retest dispatch bypasses current authorization.** Spec: *"Resolve the destination from the selected build and current target policy"* and *"Before dispatching any queued job, recheck the requester's current permission, target approval."* `execute_attempt` builds its policy from the build's **pinned** `target_config_id` (`services/retests.py:205`); new `TargetConfig` revisions never rebind builds (`routers/projects.py:318`). `pipeline.reauthorize` runs only for scan jobs. Revocation tests cover scans only (`tests/test_pipeline.py:264`).
- **Demo provenance collapses.** All four fixtures use `engine_id="vuln-1"` (`services/demo.py:106,147,188,232`). `finding_by_engine_id[...]` overwrites (`ingest.py:361`) and `_engine_evidence_exists` dedupes by engine ID (`ingest.py:385`), so only one finding per run gets engine evidence and coverage rows can't link to the right finding. Violates *"Preserve engine IDs as run-level provenance."*
- **Misleading controls.** `Finding.tsx:171-187`: header button labelled "Retest on {report build}" posts `selectedBuild`, which the separate target-build selector changes. `Mark ready for retest` (`:203-213`) always uses `data.build.id`, not the selected build.
- **Docs outrun tests.** `docs/progress.md` claims isolation verified for "evidence, artifact" — `test_api.py:166` covers project/run/build/accounts/finding/export only. "Cancel before discovery" test (`test_pipeline.py:246`) cancels before execution starts, not between stages. The 390 px overflow was measured after injecting `.topbar{position:static}` (`e2e:280`).

**Assessments:** roles, demo/live labelling, retest outcome semantics, positive controls, comparison buckets, redaction, PDF/CSV/JSON snapshots, 404 isolation and partial-result handling are sound. Deployment/isolation is honestly blocked (`LIVE_EXECUTION_ENABLED=false`). Milestone history is thin: M2–M4 share one 11,608-line commit (`0b9d286`), contrary to per-milestone commits.


## Links

- Back to [[buktirilis Index]]
