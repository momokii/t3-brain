---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A9aaf9de5-4b2f-40fd-8338-1cda8dd8f005%3Adelegate-task%3A6db67bfa-20bb-4658-846b-3ce722726f36"
project: "buktirilis"
status: "completed"
settled: true
settled_at: "2026-11-16T13:08:32.548Z"
provider: "pi"
created: "2026-11-16T13:04:44.592Z"
updated: "2026-11-23T13:08:50.033Z"
source: "t3"
generated: true
---

# Spec review — hardening diff and readiness

- Project: [[buktirilis Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-16 13:04 · user

Act as the review sub-agent for this task.

SPEC-axis code review only. Do not edit, do not run services, do not commit. Max 400 words.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/buktirilis
Fixed point: 6e11e9b. Diff: `git diff 6e11e9b...HEAD` (49 files, ~2120 insertions). Commits: 8575884, 13dc221.
Spec (read in full): /home/kelanach/.t3/userdata/attachments/f3add040-2385-4f36-b457-4d73d5c0cf16-44a0e601-0658-4c60-a918-387ea8f18c54-txt.txt

Verify the hardening diff against the spec and the claim "no code-side backlog remains, ready to test". Inspect backend/app/services/pipeline.py, releases.py, findings.py, retests.py, runs.py, routers, tests, web/src/pages/Report.tsx, Finding.tsx, web/e2e, docs/progress.md, docs/security-guardrails.md, .github/workflows/ci.yml.

Report: (a) requirements still missing/partial after this diff; (b) unrequested scope creep; (c) implemented-looking requirements that are wrong or whose documented claim is unsupported. Include whole-product gaps that matter to "ready to test" (live Strix, isolation, live auth, guided reviewer recipe editing, operator-selected routes, CI unverified, etc.), but judge only from code/docs. Quote the spec line and cite files. Distinguish blocked-by-external-prerequisite from missing implementation.

### 2026-11-16 13:04 · assistant

I'll start by reading the spec and the project context files.

### 2026-11-16 13:08 · assistant

**SPEC-axis review — `6e11e9b...HEAD`**

**(a) Still missing / partial**

1. **Operator-selected discovery routes are absent from the whole product.** Spec: “Use explicit operator-selected routes, same-scope recon, and a comparison of OpenAPI operations when both builds have a spec.” Discovery candidates are OpenAPI-diff only (`backend/app/services/releases.py:142`, `backend/app/services/pipeline.py:681`); no route-selection field exists in the run wizard (`web/src/pages/Runs.tsx`) or scope snapshot. Not externally blocked — a pure implementation gap.
2. **Fixture probing is Release-Scan-only.** `probe_prerequisites` derives fixtures from `snapshot["release_plan"]["candidates"]` (`pipeline.py:531`), so baseline runs never verify fixtures, while §3.3 requires “Verify reachability, identity, and required synthetic fixtures” for any start.
3. **Prerequisite failure fails the run instead of enumerating blocked scenarios.** Spec: “show the blocked scenarios and require an explicit choice before running with reduced scope.” `pipeline.py:511-524` fails closed with a name list and tells the operator to “submit a reduced-scope run.” Fail-closed is defensible (and matches the acceptance row), but the blocked-scenario rendering is not delivered.
4. Therefore the claim “no code-side backlog items remain” (`docs/progress.md`, “Backlog state”) is unsupported.

**(b) Scope creep** — none material; CI/audit/secret-scanning was a documented, approved task (`docs/security-guardrails.md`). Minor: the comparison E2E test now fetches runs via the API and `page.goto()`s the compare URL (`web/e2e/buktirilis.spec.ts`), dropping UI coverage of the Compare tab path.

**(c) Implemented-looking but wrong / claim unsupported**

1. **Evidence-status history is only approximately historical.** The backfill `bc51a86f486f` stamps *today’s* `findings.evidence_status` at `findings.created_at`, so `evidence_status_as_of` (`backend/app/services/findings.py:405`) returns a later “supported” for an older run’s snapshot. Progress item 10 (“comparisons/exports derive the status as of each run snapshot”) holds only for post-deploy decisions; no limitation is recorded.
2. **`_route_present` is substring containment** (`normalise_scope(route) in scope`, `findings.py`), so a live inventory entry like `/api/invoices/INV-1` will not match scope `GET /api/invoices/{invoice_id}` and the UI will falsely assert “The affected route was not present in this run’s surface inventory.”
3. Dead duplicate `selected = [...]` assignment in `probe_prerequisites` (`pipeline.py:65-72`); non-string snapshot entries yield a literal `"None"` identity name.

**Blocked-by-external-prerequisite (correctly documented, not code gaps):** live Strix execution, sandbox isolation probes, remote CI run, live authenticated exploration.


## Links

- Back to [[buktirilis Index]]
