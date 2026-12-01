---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Acf0f6042-a306-41fd-bbcc-c6c776fcb614%3Adelegate-task%3A74bdda96-d0ae-40ad-9a72-eb50eeee4e7f"
project: "idmr-alarm-sender"
status: "completed"
settled: true
settled_at: "2026-11-24T01:07:39.444Z"
provider: "opencode"
created: "2026-11-24T01:03:56.912Z"
updated: "2026-12-01T01:07:53.912Z"
source: "t3"
generated: true
---

# Research QRadar explicit-offense send contract

- Project: [[idmr-alarm-sender Index]]
- Status: `completed`
- Harness: `opencode`

## Transcript

### 2026-11-24 01:03 · user

Act as the research sub-agent for this task.

Research only, no subagents. Follow repo entry/resume rules. Parent is implementing QRadar-only explicit single-offense send (--send-offense ID) so owner can use old never-recorded offenses to test new enrichment when quiet. Parent owns worker/tests/canonical docs. Investigate primary sources: official API24 GET /siem/offenses/{id} semantics (including OPEN/CLOSED/filter independence/auth/error), existing repository source/setup/unit for installed configuration lifecycle and local deduplication/unknown safety constraints. Establish limits: no approved IDMR lookup API exists, so local ledger cannot prove remote absence after DB loss, identity change, another sender/manual insert. Proposed policy reject any already-recorded same-identity offense (sent and all nonsent states), reuse lock/schema/pipeline, no cursor mutation/backlog draining, current deployed /etc config. Write one sanitized cited note docs/QRADAR_EXPLICIT_OFFENSE_SEND_CONTRACT.md. Clearly label proposal vs source-observed facts until implemented; no runtime/config/private file mutation or live requests. Do not write other docs/state (parent handles). Return findings, citations, and objections to design. Use current model only.

### 2026-11-24 01:05 · assistant

API24’s detail endpoint supports fetching an offense directly, independently of the list filter and polling window. One important limit for the test: Ariel enrichment currently searches a lookback window ending at capture time, so an old CLOSED offense may return valid metadata but no recent event or flow rows.

### 2026-11-24 01:07 · assistant

Created the sanitized, cited research note:

[docs/QRADAR_EXPLICIT_OFFENSE_SEND_CONTRACT.md](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/docs/QRADAR_EXPLICIT_OFFENSE_SEND_CONTRACT.md)

### Findings

- **API24 direct lookup is independent of polling selection.** Detail GET documents required integer ID and optional `fields`; list filters, pagination and time bounds belong to list GET. Its response supports `OPEN`, `HIDDEN` and `CLOSED`, subject to availability and permissions.
- **Auth and errors remain mandatory.** Reuse configured SEC/Basic authentication, TLS and Version header. Official detail responses include200,404/1002,422/1005 and500/1020; general IBM documentation additionally covers401/403.
- **Proposed rejection policy is consistent with existing local deduplication:** reject any recorded `(source_instance, offense_id, destination_key)`, across all six delivery states. Preserve frozen payloads and history.
- **Installed operation must explicitly use `/etc/qradar-to-idmr/credentials.json`.** Unqualified CLI configuration defaults beside the script. The daemon holds its lock throughout its lifetime; manual live execution needs the established authorized stopped-service procedure.

### Main objections / implementation checks

1. **Local absence cannot prove remote absence** after DB loss, older-backup restoration, identity change, another sender or manual insertion. No approved IDMR lookup API is available.
2. **Old offenses may yield empty evidence:** enabled Ariel currently searches a capture-time lookback window, not the old offense’s full lifetime.
3. **Do not reuse all of `run_once`:** it changes discovery state, sweeps historical404s and drains unrelated backlog.
4. Reject recorded rows **before lease recovery or other mutations**; canonicalize leading-zero IDs and verify returned detail identity.
5. Make selected-row delivery, refusal, pause and failure outcomes distinguishable; ordinary `--once` success does not establish delivery.

**Verification:** local links passed—38 Markdown files,385 links, zero findings. New-note whitespace check passed. Only the requested note was authored; state updates remain with the parent. No runtime tests, private-file reads, live target requests or deployed changes were performed.


## Links

- Back to [[idmr-alarm-sender Index]]
