---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A7351dadf-ea52-40ce-bc78-dfece90c5dd7%3Adelegate-task%3A7675774e-a6ea-4886-aa94-1c529dd0ea71"
project: "buktirilis"
status: "completed"
settled: true
settled_at: "2026-11-15T02:19:07.812Z"
provider: "pi"
created: "2026-11-15T02:11:15.344Z"
updated: "2026-11-22T02:19:51.057Z"
source: "t3"
generated: true
---

# Spec review — BuktiRilis brief vs implementation

- Project: [[buktirilis Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-15 02:11 · user

Act as the review sub-agent for this task.

You are the SPEC axis of a code review. Do not modify any file, do not run services, do not commit. Report only.

Repository: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/buktirilis

Fixed point: the empty tree 4b825dc642cb6eb9a060e54bf8d69288fbee4904.
Diff: `git diff 4b825dc642cb6eb9a060e54bf8d69288fbee4904..HEAD` (136 files, ~33.5k insertions).
Commits: a0eeedb, 0b9d286, 27fedbe, ca9abd7, 8c1de93, 2b90d05, 6a00f17.

The originating spec is the attached brief at:
/home/kelanach/.t3/userdata/attachments/f3add040-2385-4f36-b457-4d73d5c0cf16-44a0e601-0658-4c60-a918-387ea8f18c54-txt.txt
Read it in full. Section 8 (acceptance paths) is the priority checklist; Sections 3-6 define required behavior. Treat claims in docs/progress.md as claims to verify, not evidence.

Inspect the implementation (backend/app/routers, backend/app/services, backend/tests, web/src, web/e2e, compose.yaml, lab) and, where feasible without starting services or using credentials, verify:
(a) requirements the spec asked for that are missing or partial;
(b) behaviour in the diff that wasn't asked for (scope creep);
(c) requirements that look implemented but where the implementation looks wrong or the documented claim is unsupported.
Quote the spec line for each finding and cite the relevant file/route/service. Specifically assess: roles/permissions, live vs demo boundaries, retest semantics, comparison buckets, Release Scan staging, evidence/redaction, exports, access isolation, execution reliability, mobile/a11y, deployment/isolation, and whether any backlog task is genuinely complete vs blocked.

Under 400 words.

### 2026-11-15 02:11 · assistant

I'll start by reading the spec brief in full, then inspect the implementation.

### 2026-11-15 02:19 · assistant

## SPEC review — BuktiRilis vs brief

**1. Retest attempt mode is deployment-derived, not record-derived**
§4.5: "Preserve mode in runs, attempts, exports, and reports." `routers/findings.py:398` computes `mode=(get_settings().demo_enabled and "demo") or "live"` for developer retests and guided submissions, while `services/releases.py:225` correctly passes `run.mode`. On the shipped deployment (`docs/progress.md`: `APP_ENV=staging`, demo seed on) every attempt against a live build is recorded and exported (`retests.py:531`) as `demo`. Wrong value, not a missing feature.

**2. Demo records can drive live Release Scan verdicts**
§4.5: "Keep demo records out of live comparisons and verdicts." The guard exists only in `services/findings.py:774` (Compare route). Release Scan preflight (`services/runs.py:386-415`) checks project + completed status only, and `releases.py:51` snapshots candidates from any baseline. Flipping `DEMO_SEED_ENABLED` leaves old demo runs selectable as baselines, so their candidates produce live `Regressed`/`Fix Verified` rows.

**3. Stage-level reauthorization missing**
§4 Release Scan: "recheck authorization when each stage starts." `pipeline.py:223` is the only `reauthorize()` call; discovery reuses the preflight `policy` (`pipeline.py:256`) with no membership/policy reload. Narrowing the target policy during `verify_known` does not block discovery. Only pre-dispatch revocation is tested (`tests/test_pipeline.py:246,272`).

**4. Superseded recipe revisions are not treated as incomparable**
§4: "A late attempt … against an old build or superseded recipe must not change the current build's outcome." `findings.py:153 latest_observation()` filters by build and `accepted` only — `Observation` carries no recipe revision, and staleness comes solely from build identity (`pipeline.py:606`). A replay under an older revision still sets the current outcome.

**5. Deployment deviations**
`compose.yaml`: the deliberately vulnerable lab joins `backend` alongside `api` and `db` with `internal: false` — §4.5 "Prefer an isolated scan network for the bundled lab", "must not reach the control plane, database". `api` declares no `healthcheck` while `web`/`worker` gate on `service_healthy`, so progress.md's "api/db/lab healthy" is unsupported.

**6. Milestone history partial**
§7 requires a reviewable commit per milestone; M2–M4 (plus part of M6) are collapsed into `0b9d286` (11.6k lines) and M1 into `a0eeedb` (20.9k).

**Correctly scoped:** live Strix execution and sandbox isolation are honestly **Blocked**; roles (`deps.py:101`), exports/redaction (`redaction.py:112`), coverage denominators (`ingest.py:719`), cross-project 404s, and bucket rules are implemented as specified — though progress.md labels Release Scan discovery "Verified" when it is fixture-only (`pipeline.py:413`).


## Links

- Back to [[buktirilis Index]]
