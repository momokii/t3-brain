---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ab2a4376e-ef0a-43b2-b9bb-8f270a515920%3Adelegate-task%3A9973e49f-5d8a-487e-a01e-da0cfc88bd73"
project: "idmr-alarm-sender"
status: "completed"
settled: true
settled_at: "2026-11-20T10:00:11.407Z"
provider: "opencode"
created: "2026-11-20T09:50:51.209Z"
updated: "2026-11-27T10:00:18.918Z"
source: "t3"
generated: true
---

# Historical 404 auto-recovery standards review

- Project: [[idmr-alarm-sender Index]]
- Status: `completed`
- Harness: `opencode`

## Transcript

### 2026-11-20 09:50 · user

Act as the review sub-agent for this task.

Read-only standards/security review of the new historical safe404 recovery change. Owner now explicitly expects automatic periodic retry of earlier blocked404 rows when IDMR_SAFE_RETRY_404=true; previous future-only policy was insufficient. Focus Store.requeue_safe_404 and its run_once call/counter, tests/test_recovery.py new auto-history tests, README/DEPLOYMENT expanded semantics. Preserve all prior dirty recovery/visibility work. New policy: only same source/destination blocked404 with allowed diagnostic/no active claim, complete finished404-only history with matching attemptcount/hash, valid frozen bodyhash/audit; schedule retry with durable min5sec backoff, append automatic_safe_404_requeue audit, never reset body/client/attempts. Other blocks/unknown/history mismatch excluded; paused/no flag no sweep; dryrunmemory doesn'ttouchinstalledDB. No newAPI/schema/unit/setup change or live deployment. Review SQL NULL/type/count/history gaps, cross-identity risk, concurrency/atomicity, malformedstate, starvation/limits and upgrade authorization clarity. Code is uncommitted currentworkingtree on master, priorHEAD91bf5cb; don'treviewunrelatedchanges asnew. Read repo AGENTS/resume/standards/currentnewownerconstraint. No filesedited/agents/liveaccess/commits. Narrow syntheticreproallowed, parent fullsuite. Under400words concretefindings severity/fileline/proof, ornone. Same currentmodel.

### 2026-11-20 10:00 · assistant

**One P2 finding: malformed attempt history can pass the automatic-replay gate.**

- **Location:** [qradar-to-idmr.py:1438–1444](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/qradar-to-idmr.py:1438).
- **Problem:** Count equality, numeric bounds and uniqueness do not prove a complete integer attempt sequence because SQLite’s schema is non-STRICT. Likewise, `ended_at_ms IS NOT NULL` accepts non-timestamp values. Consequently, inconsistent history can be automatically authorized for another POST, contrary to the stated exclusion policy.
- **Proof:** A narrow synthetic reproduction using the actual `Store(':memory:')` and unchanged schema returned `requeued=1` for both:
  1. `attempt_count=2` with attempt numbers **1 and 1.5**—integer attempt 2 is missing.
  2. Two otherwise matching404 attempts with **`ended_at_ms=''`**—neither has a valid completion timestamp.
  
  Both malformed histories persisted successfully without bypassing schema constraints. The valid integer-history control also returned `requeued=1`.
- **Recommendation:** Require integer storage types for attempt numbers and completion timestamps, validate completion-time consistency, and establish the exact `1..attempt_count` sequence before requeueing. Extend the new exclusion tests with fractional attempt numbers and malformed completion timestamps.

No additional concrete findings in the scoped identity filtering, transaction/claim handling, minimum persisted delay, bounded sweep, paused/no-flag paths, dry-run database isolation, or expanded upgrade-authorization wording.

Review was read-only; reproduction used only in-memory synthetic SQLite. No files edited, live access, agents or commits. Full-suite verification remains with the parent.


## Links

- Back to [[idmr-alarm-sender Index]]
