---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ab2a4376e-ef0a-43b2-b9bb-8f270a515920%3Adelegate-task%3A7fdac627-3fb4-4302-b58c-92fc2ac646fc"
project: "idmr-alarm-sender"
status: "completed"
settled: true
settled_at: "2026-11-20T10:04:31.994Z"
provider: "opencode"
created: "2026-11-20T09:55:30.459Z"
updated: "2026-11-27T10:05:19.532Z"
source: "t3"
generated: true
---

# Historical 404 auto-recovery spec review

- Project: [[idmr-alarm-sender Index]]
- Status: `completed`
- Harness: `opencode`

## Transcript

### 2026-11-20 09:55 · user

Act as the review sub-agent for this task.

Read-only SPEC review new historical safe404 auto-requeue. Latestownerrequirement: oldthree persistedblocked404 were neverretried despiteflagtrue; owner expects periodicautomaticrecovery. Check actualStore.requeue_safe_404/run_once counter/tests and README/DEPLOYMENT policy expansion; don'tedit orliveaccess/commit/spawn. Explicitopt-in IDMR_SAFE_RETRY_404 nowcovershistorical aswellfuture404 only; sameidentity/validfrozenhash/completeconclusive404history/audit/no claim required; scheduledbackoffmin5 not immediatePOST, oldbody/client/attemptsauditpreserved, cap/sweepbounded, unknown/other/inconsistentblocks notblanketreplayed. Callafterprocessinggate, beforediscoverysoqueuedrecoveryindependentofsource success; dryrunliveDBuntouched, false/pauseunchanged. Withvalidone-attempt404row andflagtrue: blocked->retry/delayed firstcycle, later201->sent attempt2; persistentnew404 staysretry no repeatedrequeueaudit. No extra flag/manualunblock requiredfor eligiblerows, noAPI/schema/setup/backend/syncchanges. Prior accepteddirtyvisibility/recovery stayspreserved. BaselineSHA90275560308ee494384624eb305407a8f245f0db51ef26e07373f8085e2848fe was previousworkingtree, HEAD91bf5cb older; focusnewhelper/newtests docs. ReadAGENTS/resume. Under400words missing/partial/wrongrequirements, especiallycasesoldrowsremainunscheduledorfalsereplayed and misleadingdocs/upgrade.Syntheticnarrowreproallowed parentfullsuite.No private/liveaccess ormutations. Returnfindingsorclear.

### 2026-11-20 10:04 · assistant

**Two SPEC gaps found.**

1. **P2 — Newly requeued historical rows can POST during the first recovery cycle.**  
   [Requeue scheduling](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/qradar-to-idmr.py:1461) occurs before discovery, but [due selection](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/qradar-to-idmr.py:1810) uses a fresh timestamp afterward. Discovery lasting beyond the backoff makes that row immediately eligible within the same cycle. Synthetic reproduction with a valid one-attempt404 row, five-second cap and ten-second simulated discovery produced `auto_requeued_404=1, sent=1`, with attempt2 POSTed that cycle. This violates the specified first-cycle `retry/delayed`, later-cycle send behavior and the README’s “Next due cycles send” expectation. Exclude rows requeued during this pass from its send selection; add a slow-discovery regression.

2. **P2 — Internally inconsistent attempt timing is accepted as conclusive history.**  
   The [history eligibility predicate](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/qradar-to-idmr.py:1439) requires a non-null completion time but never checks it against the attempt start. A synthetic row whose only404 attempt had `ended_at_ms = started_at_ms - 1` was automatically requeued. This contradicts the explicit exclusion of inconsistent histories and [documented eligibility](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/README.md:1039). Reject impossible attempt timing and cover it in the exclusion tests.

Otherwise, inspected paths implement flag/pause gating, memory-only dry-run, identity/hash/history filtering, preserved payload/audit/attempts, and explicit upgrade-policy expansion.

**Verification:** narrow synthetic reproductions only, temporary SQLite and mocked HTTP/clock; no network requests, private/live access, repository edits, commits or spawning. Full suite left to parent.


## Links

- Back to [[idmr-alarm-sender Index]]
