---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A73642a44-66d5-437d-ab41-af587fbc2d03%3Adelegate-task%3A9612f724-491d-4d0a-b2aa-2e660a884c7d"
project: "idmr-alarm-sender"
status: "completed"
settled: true
settled_at: "2026-11-24T09:45:30.409Z"
provider: "opencode"
created: "2026-11-24T09:35:28.007Z"
updated: "2026-12-01T09:46:02.295Z"
source: "t3"
generated: true
---

# Research event details and custom payload fields

- Project: [[idmr-alarm-sender Index]]
- Status: `completed`
- Harness: `opencode`

## Transcript

### 2026-11-24 09:35 · user

Act as the research sub-agent for this task.

Research-only no subagents/runtime edits. Follow repo rules. User wants per-event analyst popup details through supported QRadar APIs: normalized event name/description/category, event magnitude/relevance/severity/credibility, username, start/storage/log-source clocks, IP/ports/NAT/IPv6/MAC/domain, log source, QID, matched/partially matched CRE rules, annotations, custom properties varying by event, raw payload (UI utf/hex/base64). Parent and another researcher own list/membership/timebounds/pagination; focus field/property/payload capabilities and UI-only gaps. Fresh official IBM API24 metadata (/ariel/databases/events,/ariel/functions) and custom-property management endpoints plus AQL docs. Verify SELECT * actual scope (does it include custom properties?), how to discover/query quoted custom fields safely, known supported functions QIDNAME/QIDDESCRIPTION/UTF8/RULENAME etc ONLY when primary sources substantiate, payload encoding/lossless limitations and event identity no invented universal ID. Separate stored event facts from current asset/geo lookups and UI-computed/partially-matched historical info. Write sanitized cited docs/QRADAR_EVENT_DETAIL_API_CAPABILITIES.md, with per-field capability matrix and explicit target metadata/permission/projection limitations. No real user addresses/emails/identifiers/hosts/home/tmp in docs. Don't fetch private console or build undocumented UI endpoints. No source/config/test/state edits beyond your note. Return findings + sources + missing guarantees. Current model only.

### 2026-11-24 09:42 · assistant

The current IBM 7.5 AQL guide explicitly documents storage time as `endTime`, matched rules as `creEventList`, and partial-match lists as queryable fields. It also documents `BASE64(payload)`, so payload export can preserve the stored bytes without relying on UTF-8 decoding. The `SELECT *` wording is inconsistent across IBM guides; I’ll record that limitation and recommend explicit custom-property projections.

### 2026-11-24 09:45 · assistant

Created the sanitized, cited report: [QRADAR_EVENT_DETAIL_API_CAPABILITIES.md](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/docs/QRADAR_EVENT_DETAIL_API_CAPABILITIES.md).

### Key findings

- **Most normalized popup fields are documented AQL projections**, including event magnitude/relevance/severity/credibility, NAT, IPv6, MAC, domain, username and source references.
- **Storage time is documented as `endTime`** in the current IBM 7.5 AQL guide. Preserve it separately from receipt `startTime` and log-source `deviceTime`; validate actual target types.
- **Partial CRE matches are queryable:** IBM lists `partialMatchList` and `partialorMatchList`, alongside matched-rule `creEventList`. Exact popup rendering and historical CRE evaluation details remain unverified.
- **`BASE64(payload)` is officially documented**, as are `UTF8(payload)`, `QIDNAME`, `QIDDESCRIPTION` and `RULENAME`. Base64 can preserve available stored bytes; UTF-8 text alone does not establish byte fidelity.
- **`SELECT *` does not establish exhaustive custom-property export.** IBM’s User Guide says “default columns,” while its AQL guide says “all columns.” Explicit metadata-driven custom-property projections are the supported, defensible approach.
- Custom-property management endpoints expose definitions, enabled expressions and applicability. Their **`payload` fields are UI test payloads**, not selected-event payloads.
- **Annotation text parity remains an evidence gap.** No substantiated annotation-text projection was found; `adekey`/`adevalue` must not be relabeled without evidence.
- **No universal unique event-occurrence ID was established.** QID classifies event type; `qideventid` is a DSM mapping value.

### Sources and limits

Freshly retrieved official **API24 metadata/function/property endpoints** and current **IBM 7.5 AQL/User Guide PDFs**, all linked in the report. Target metadata, permissions, actual star expansion, binary limits, historical rule/property definitions and downstream UI fidelity remain unverified.

Only the requested note was added. Existing changes were preserved; shared state was reviewed and left for parent integration. No private-console access, runtime/config/test/state edits, or subagents.


## Links

- Back to [[idmr-alarm-sender Index]]
