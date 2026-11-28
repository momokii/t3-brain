---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ad03febea-0e2a-43e6-b2f0-7748c3c4a0aa%3Adelegate-task%3A1f976833-c756-4c66-84b9-8834018a082f"
project: "idmr-alarm-sender"
status: "completed"
settled: true
settled_at: "2026-11-20T02:54:26.653Z"
provider: "opencode"
created: "2026-11-20T02:47:57.918Z"
updated: "2026-11-27T02:55:26.363Z"
source: "t3"
generated: true
---

# Snapshot visibility spec review

- Project: [[idmr-alarm-sender Index]]
- Status: `completed`
- Harness: `opencode`

## Transcript

### 2026-11-20 02:47 · user

Act as the review sub-agent for this task.

Independent SPEC/correctness review of current QRadar INSERT-ONLY snapshot visibility implementation. Read AGENTS/resume. No files edited, commits, agents or private/live access. Owner explicitly: IDMR has no alarm update endpoint; retainbackend/API, put futurecontextsync in projectbacklog, enrichinitialinsert; mapexistingfields onlywhenmeaningmatches, else structuredqradar_extra_data. Spec qradar-to-idmr/SNAPSHOT_VISIBILITY.md, topDECISIONS entry20Nov/TASK042+043; primarycontract docs/QRADAR_SNAPSHOT_COLLECTION_CONTRACT.md. Workingtree uncommitted with acceptedpriorrecovery changes overHEAD91bf5cb; newcode SnapshotVisibility/project_values/query_ip/redact_event_text; config flags/newexamples; QRadarqueryrunner+hooks; normalizerwrapper; tests/test_snapshot_visibility.py and pagingfixturetime adjustment. Required: legacydefault1.0/golden unchanged; 47roots/basicEventskeys unchanged; enabled latestNdesc with explicittimehorizon and optional rich events/flows/aggregates/context1.1, metadata-discovered fields, no forcedscore/actorroles, source/asset/globalcounts scope; sharedcooperative budget/byte/text/entitycaps and partialstatusfallback withoutstrandingvalidbasealarm; no unsupportedsecretparams/rawobjects, rawtextoptinbounded; no repeateduncertainoptionaljobsubmit, interruptionguardallkinds; no refresh/reinsertofexistingfrozen/sent snapshots; no SQLitemigration/setup/unit/dependency/backend changes. Compareactualcode/docs/tests; findmissing/partial requirements, scopecreep, bad fallback/identity/limit behavior. Be strict aboutfailures and already-frozen retry preservation, mode flags, disabling/queryerrors. Parent handles finalfullsuite and receipts; don'tflagnot-yet-written finalreceipt. Under500words concreteactionable findingsseverity/file/line and supporting specphrase. Canrun narrow syntheticlocalrepro ifneeded, notfullsuite. No changes. Reportnoactionablefindingsifnone. Same modelonly.

### 2026-11-20 02:53 · assistant

## Three actionable findings

1. **P1 — Optional event sampling can permanently block a valid base alarm.**  
   [qradar-to-idmr.py:1273–1277](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/qradar-to-idmr.py:1273) checks payload size **after adding optional root events but before invoking the visibility fallback**. Reproduction: a 2,999-byte base fits `MAX_PAYLOAD_BYTES=4096`; ten events with bounded 512-character usernames raise `Blocked("payload_exceeds_limit")`. Preparation handling permanently blocks the delivery.  
   **Required fix:** include optional root-event rows in budget degradation, keeping event metadata aligned with retained rows, before rejecting an otherwise valid base. Add this regression; the current budget test only exercises extension overflow.  
   **Spec:** [“Optional enrichment must not strand an otherwise valid base alarm”](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/SNAPSHOT_VISIBILITY.md:164).

2. **P2 — Additional Ariel searches bypass an active source cooldown.**  
   [qradar-to-idmr.py:591–603](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/qradar-to-idmr.py:591) checks deadline/shutdown, but not `rate_limit_until_ms`. Only the event entry point has that guard; aggregate/flow searches use `ariel_rows` directly. Reproduction: event creation returns HTTP429 with `Retry-After: 120`; normalization nevertheless attempts **three POSTs**, submitting category and log-source searches during cooldown.  
   **Required fix:** enforce cooldown immediately before every Ariel submission and report those branches unavailable without submitting.  
   **Supporting contract:** [cooldown “prevents new source reads/job creation”](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/README.md:958).

3. **P2 — Asset projection silently conflates unknown and truncated associations with complete arrays.**  
   [qradar-to-idmr.py:950–969](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/qradar-to-idmr.py:950) converts missing/malformed `users` and `hostnames` into `[]`, and silently slices matching interfaces/IPs/users/hostnames to ten. Reproduction: an omitted `users` field becomes `users=[]`; eleven users become ten with **no truncation/omission marker**, while the enclosing lookup remains available.  
   **Required fix:** preserve missing/invalid versus successful-empty states and report each applied nested cap. Add missing/null and eleven-item fixtures.  
   **Spec:** [“unknown fields … remain distinct” and projections “report known omissions/truncation”](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/SNAPSHOT_VISIBILITY.md:117).

Narrow synthetic in-memory probes reproduced these findings. No files edited, commits, child agents, private/live access, or full-suite execution. State records reviewed; parent owns updates and final receipts.


## Links

- Back to [[idmr-alarm-sender Index]]
