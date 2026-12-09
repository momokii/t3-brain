---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A678bf6f4-aa20-4732-be50-d11913a19b23%3Adelegate-task%3A9da73ac4-20d1-492f-87aa-2906d799baba"
project: "idmr-alarm-sender"
status: "completed"
settled: true
settled_at: "2026-12-02T01:05:14.539Z"
provider: "opencode"
created: "2026-12-02T01:02:56.807Z"
updated: "2026-12-09T01:05:31.652Z"
source: "t3"
generated: true
---

# Research Wazuh exporter tradeoffs

- Project: [[idmr-alarm-sender Index]]
- Status: `completed`
- Harness: `opencode`

## Transcript

### 2026-12-02 01:02 · user

Act as the research sub-agent for this task.

Research only same mainstream Wazuh Python sender backlog issue. Fetch primary docs on Requests connection pooling behavior, Elastic alert schema restrictions, Logstash/OTel queue/export tradeoffs. Return cited findings in final; no file edits, no production access. Focus on exact behavior parity.

### 2026-12-02 01:04 · assistant

**A persistent `requests.Session` is the closest fit for exact behavior parity.** It can reduce IDMR connection setup without changing the sender’s sequential delivery model. Logstash and OpenTelemetry can absorb bursts, but their built-in queues acknowledge a different step in delivery. Neither is a drop-in replacement for the current POST-then-Elasticsearch-ACK flow.

### Requests: pooling without changing delivery semantics

The mainstream sender picks a bounded, oldest-first batch before sending. It sends one JSON POST at a time, treats the final HTTP status `<400` as acceptance without inspecting the body, and retries `>=400` responses or exceptions within its configured attempt limit and backoff. After acceptance, it attempts to write `ACK_FIELD: "Yes"` to the same Elasticsearch document. An ACK failure is logged separately and still counts as `sent`. Pacing follows the send attempt. [Selection code](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/alarm-to-idmr.py:532) · [Send and ACK code](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/alarm-to-idmr.py:1081) · [Pacing](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/alarm-to-idmr.py:1028)

- Top-level `requests.post()` creates and closes a Session per call. One longer-lived Session can reuse an eligible connection if the server or proxy keeps it open. Requests’ default non-streamed response consumes the body, allowing the connection to return to the pool. Calls remain blocking; pooling does not remove selection, POST response wait, source ACK, or pacing. [Requests API source](https://requests.readthedocs.io/en/latest/_modules/requests/api/) · [Keep-alive](https://requests.readthedocs.io/en/latest/user/advanced/#keep-alive)
- **Cookie carryover is the easy parity bug.** A persistent Session retains response cookies across calls; the current one-shot calls do not carry them into the next attempt or alarm. A parity check should cover that, redirects, per-request headers/auth, proxy and TLS behavior, the existing timeout, and no extra adapter retries. A scalar Requests timeout applies separately to connect and read; it is not a whole-request wall-clock limit. Increasing pool size alone adds no concurrency to this loop, and with nonblocking pooling the size limits retained connections rather than all open connections. [Requests Sessions](https://requests.readthedocs.io/en/latest/user/advanced/#session-objects) · [Retries](https://requests.readthedocs.io/en/latest/user/advanced/#example-automatic-retries) · [Timeouts](https://requests.readthedocs.io/en/latest/user/advanced/#timeouts) · [urllib3 pool behavior](https://urllib3.readthedocs.io/en/stable/advanced-usage.html#customizing-pool-behavior)

### Elastic: ACK visibility is a separate backlog cost

The sender’s query excludes **any indexed value** of `ACK_FIELD`; its in-process guard skips only a source value equal to `"Yes"`. An already-ACKed hit reaching that guard shows the two checks disagreed in that search snapshot. It does not establish the mapping cause. Replacing either check with a term query or a runtime-field filter would require parity testing: indexed `"No"` and source-only `"Yes"` are treated differently today. [Query and sort](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/alarm-to-idmr.py:640) · [Elastic `exists` semantics](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-exists-query)

For **Elastic-managed detection alert indices**, Elastic explicitly says not to change mappings because doing so can break rule execution and alert indexing. It recommends runtime fields for added read-time fields and `fields` rather than `_source` for programmatic retrieval. Neither recommendation makes a custom ACK indexed, and Kibana’s

… (dipotong, 7118 karakter)


## Links

- Back to [[idmr-alarm-sender Index]]
