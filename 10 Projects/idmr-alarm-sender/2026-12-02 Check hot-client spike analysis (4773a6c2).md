---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A9a5bb03e-c540-45db-85fe-076b8d8a01b1%3Adelegate-task%3A4773a6c2-074b-4b76-a6cd-1693591d641b"
project: "idmr-alarm-sender"
status: "completed"
settled: true
settled_at: "2026-12-02T09:48:09.534Z"
provider: "opencode"
created: "2026-12-02T09:47:09.003Z"
updated: "2026-12-09T09:48:40.151Z"
source: "t3"
generated: true
---

# Check hot-client spike analysis

- Project: [[idmr-alarm-sender Index]]
- Status: `completed`
- Harness: `opencode`

## Transcript

### 2026-12-02 09:47 · user

Act as the research sub-agent for this task.

Read-only independent research cross-check docs/WAZUH_SENDER_HOT_CLIENT_SPIKE.md against resolve_client/fetch_poll_batch and primary FIFO queue ordering sources. Check math (2-worker skew bound), batch starvation, and decision paths. No edits or live access, no subagents. Return concise findings.

### 2026-12-02 09:48 · assistant

The [hot-client spike note](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/docs/WAZUH_SENDER_HOT_CLIENT_SPIKE.md) is sound. The main clarifications are that one capped batch proves deferral, not sustained starvation, and that client FIFO needs an explicit failure policy if it means order of delivery in IDMR.

- **Two-worker math checks out.** With unchanged per-alert work and serial processing within each client, the batch takes at least `max(N/2, H)` work units, so the speedup is at most `min(2, N/H)`. The five values are correct: **1.00×, 2.00×, 1.11×, 1.00×, 1.00×**. With unequal costs, use the busiest client’s share of serial service time. This bounds total send-stage time, not the hot client’s own drain rate.
- **Selection is the bottleneck in the all-hot fixture.** [`resolve_client`](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/alarm-to-idmr.py:517) uses the configured client in `fixed` mode, or the first matching prefix in map insertion order, with `PAC` as fallback. [`fetch_poll_batch`](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/alarm-to-idmr.py:532) caps the batch before routing; [the caller](/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/wrk-ptg/idmr-alarm-sender/alarm-to-idmr.py:640) sorts by ascending `@timestamp`. A quiet client outside the cap cannot use an idle worker. Repeated starvation requires enough work to keep ranking ahead of it, for example failed or unACKed hot alerts that remain eligible. Newer arrivals alone do not jump ahead.
- **The decision paths are right.** Use two workers for balanced *admitted* work if cross-client reordering is acceptable, with a shared attempt cap. Address quiet-client delay at selection. To speed up one hot client, reduce serial work, verify a compatible bulk contract, or narrow the ordering scope to genuinely independent groups. Treat durable retention separately. [AWS FIFO delivery logic](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/FIFO-queues-understanding-logic.html) confirms per-group ordering and cross-group concurrency; [AWS’s backlog guidance](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/avoid-backlog-with-the-same-message-group-id.html) also documents how a finite scan can block later groups. Before staging, specify whether FIFO means **attempt order** or **receiver-visible order**: a serial lane alone cannot guarantee the latter if an earlier alert fails or is retried in a later poll.

Static cross-check only; no fixture rerun or live sender access.


## Links

- Back to [[idmr-alarm-sender Index]]
