---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ad03febea-0e2a-43e6-b2f0-7748c3c4a0aa%3Adelegate-task%3A923885f0-5d60-4641-b348-b7d1e1555459"
project: "idmr-alarm-sender"
status: "completed"
settled: true
settled_at: "2026-11-20T02:52:53.712Z"
provider: "opencode"
created: "2026-11-20T02:46:46.919Z"
updated: "2026-11-27T02:53:25.819Z"
source: "t3"
generated: true
---

# Snapshot visibility standards review

- Project: [[idmr-alarm-sender Index]]
- Status: `completed`
- Harness: `opencode`

## Transcript

### 2026-11-20 02:46 · user

Act as the review sub-agent for this task.

Independent standards/security/correctness review of QRadar insert-only visibility implementation. Read AGENTS/resume/standards; preserve all dirty work and do not edit/commit/live-access. Baseline HEAD91bf5cb includes prior accepted recovery in dirty diff; focus NEW SnapshotVisibility/project_values/query_ip/redact_event_text, QRadar events/ariel_rows/get_json/address/type hooks, normalize wrapper, new config flags and tests/test_snapshot_visibility.py. Owner confirms no IDMR update API/backend changes; enrich before first insert only, later sync deferred TASK043. Required root47/basic event keys preserved; rich details in extra.context/evidence conditional1.1; defaults off preserve1.0 golden. Budget/row/text/bytes/partial states and domain/IP-safe asset matching; no sensitive protocol parameters/status text, raw logs separately opt-in/redacted; interrupted optional jobs never resubmitted; no new SQL schema/setup/module. Spec/current operator contract qradar-to-idmr/SNAPSHOT_VISIBILITY.md and topDECISIONS/TASK042; research docs/QRADAR_SNAPSHOT_COLLECTION_CONTRACT.md has exact API24 JSON shapes. Parent owns final suite/doc receipts. Review safety of malformed optional JSON, unexpected schema, deadline propagation/reset, filters, byte fallback, query metadata/alias/order, per-offense vsglobal counts, secret/rawtext exposure. Apply standards plus heuristic smells: names, duplication, feature envy, data clumps, primitive obsession, repeated switches, shotgun surgery, divergent responsibilities, speculative generality, message chains, middleman/refused bequest; repo conventions override, label judgement only. Under500words concrete actionable findings severity/file/line/reproduction. No agents or file edits; may run narrow LOCAL synthetic repro if needed, not full suite. Report zero if none. Same modelonly.

### 2026-11-20 02:52 · assistant

**Three actionable findings**, reproduced with local synthetic responses:

1. **High — Optional JSON can terminate the daemon instead of degrading enrichment.**  
   [qradar-to-idmr.py:486–489](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/qradar-to-idmr.py:486), with new optional-read boundary at lines 869–875.  
   **Reproduction:** Return HTTP 200 from `/api/asset_model/assets` containing `b'[' * 10000 + b'0' + b']' * 10000`—20,001 bytes, below the default response cap. `json.loads` raises `RecursionError`, which escapes `SnapshotVisibility.read`, `normalize`, preparation handling, and the daemon’s exception handlers. An optional response therefore prevents insertion and terminates processing.  
   **Fix:** Translate JSON decoding depth failures into a categorical `WorkerError` at both GET and Ariel-create decoding boundaries, allowing existing unavailable-state handling to preserve the base alarm. Add a narrow regression.

2. **Medium — New optional searches bypass QRadar’s active rate-limit cooldown.**  
   [qradar-to-idmr.py:595–601](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/qradar-to-idmr.py:595).  
   **Reproduction:** Enable context and Ariel; return HTTP 429 with `Retry-After: 60` from the asset lookup. The worker records the cooldown but subsequently submits **two aggregate search POSTs** during it. Their polling GETs then reject the same cooldown, leaving unnecessary jobs whose results cannot be collected. Unlike `events()`, the new shared submission path does not check `rate_limit_until_ms`.  
   **Fix:** Enforce cooldown immediately before every Ariel submission and record unavailable/cooldown evidence without creating a job. Cover a 429 occurring between successful event collection and aggregate collection.

3. **Medium — HTTP 200/null is falsely reported as available optional context.**  
   [qradar-to-idmr.py:983–1031](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/qradar-to-idmr/qradar-to-idmr.py:983).  
   **Reproduction:** Return HTTP 200 with body `null` from log-source detail, assets, or geolocation. All three branches emit `status: "available"` despite receiving the wrong documented schema; assets/geolocation also emit empty records. The `data is not None` guards conflate decoded JSON null with the sentinel for an already-recorded lookup failure.  
   **Fix:** Validate expected response shapes whenever the read state is available; classify null as `invalid_*_response`, preserving genuine read-failure reasons. Add null-response regressions.

Review remained read-only; synthetic probes used mocked source HTTP. No full suite or live access was performed. State records were reviewed; final receipts remain parent-owned.


## Links

- Back to [[idmr-alarm-sender Index]]
