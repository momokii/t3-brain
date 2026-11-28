---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A1fac74a4-3969-4375-b6ac-24f5c3ea8b65%3Adelegate-task%3A89483a22-2320-435e-9104-70f360b489ad"
project: "buktirilis"
status: "completed"
settled: true
settled_at: "2026-11-18T15:48:54.913Z"
provider: "pi"
created: "2026-11-18T15:01:14.248Z"
updated: "2026-11-25T15:49:10.296Z"
source: "t3"
generated: true
---

# Research next move for BuktiRilis monodeploy

- Project: [[buktirilis Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-18 15:01 · user

Act as the research sub-agent for this task.

Research the next move for the BuktiRilis v1 single-VM ("monodeploy") live Strix pilot. This is a READ-ONLY research task: no code, config, test, dependency, or deployment changes. Write exactly one Markdown note and report its path.

Repository: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/buktirilis

Read the required project context first: CLAUDE.md, .claude/AGENT_RULES.md, .claude/SECURITY_STANDARDS.md, .claude/state/CURRENT_STATUS.md, docs/progress.md, docs/monodeploy.md, docs/strix-contract.md, compose.mono.yaml, and the live run's sanitized artifacts if useful. Do NOT read .env, .env.live, credentials files, or print secrets. Do not start scans or mutate containers.

Current facts to verify, not assume:
- Single VM runs db/api/worker/web/lab plus Strix 1.7.1 in the worker; only the worker gets /var/run/docker.sock.
- Live baseline on http://100.124.184.116:3100 (Kevelry, anonymous public read-only) completed with 0 findings, 4/12 checks tested, 7 not run, 1 needs review; run 69cbc6dc-a42b-4822-aac6-914b64f9073f.
- Strix sandbox image ghcr.io/usestrix/strix-sandbox:1.4.1; worker gets group_add host docker GID; no host firewall/egress isolation.
- OpenCode Go required the x-opencode-session header; model is openai/deepseek-v4.1-flash via https://opencode.ai/inference/go/openai/v1.
- make security currently fails on 4 high dev-only picomatch/fdir/tinyglobby/vite audit advisories.
- Target 8501 (BoxBox Replay) is reachable but no credentials are configured.

Questions to answer from primary sources:
1. What is the safest practical v1 next step: run 8501 or an authenticated target, complete the 7 coverage gaps, or harden isolation first? Give a prioritized sequence, not a generic checklist.
2. Can Strix's sandbox be constrained on a single VM without a separate host? Verify the actual Strix knobs (STRIX_DOCKER_SANDBOX_NETWORK and related env vars), Docker network/egress options, and whether an allow-listed proxy or internal network can still reach the model endpoint and the host target. Cite source code/docs.
3. What exactly do the 7 gaps mean for coverage, and what is the smallest evidence-producing follow-up (Strix standard depth, guided retest, or manual/API replay)? Use the real artifact/coverage JSON.
4. What should be done about the npm audit advisory? Verify the advisory, affected ranges, fixed versions if any, and whether a Vite major upgrade is justified or a documented dev-only deferral is the honest choice.
5. What is the right next target/profile for an access-control assessment: 8501, an authenticated app, or a controlled lab? Identify what credentials/fixtures would be required; do not invent target details.

Use high-trust primary sources: the installed Strix source at /tmp/strix-venv/lib/python3.12/site-packages/strix (and its GitHub source/docs for the same version), Docker official docs, OpenCode/OpenCode Go official docs, npm/GitHub advisory data, OWASP API Security Top 10 / ASVS / WSTG, and the project's own artifacts. Follow claims to the owning source. Distinguish verified facts from recommendations.

Output: docs/research/2026-11-18-monodeploy-next-steps.md, matching the existing docs/research/*.md convention. Include: short verdict; evidence table with source URLs/local paths; a decision matrix for the next-step options; the isolation options with feasibility on this host; the coverage-gap analysis; npm advisory triage; recommended ordered actions with exit criteria; and a "what is still unverified" section. Cite every factual claim.

Do not commit. Do not edit anything except that one Markdown file. If a source is inaccessible, say so and explain the impact. Keep the note useful to the next engineer, not a transcript.

### 2026-11-18 15:01 · assistant

I'll start by loading the required project context and verifying the current state.

### 2026-11-18 15:38 · assistant

Now I have the evidence base. Writing the note.

### 2026-11-18 15:48 · assistant

**Written:** `docs/research/2026-11-18-monodeploy-next-steps.md` (222 lines, untracked; nothing else changed, nothing committed).

## What the research changed vs. the current backlog

Five claims in `CURRENT_STATUS.md` / `TASK_QUEUE.md` did not survive verification:

1. **The seven gaps are not seven untested surfaces.** `coverage.json` shows 1 `needs_follow_up`, 5 `unrecorded_risk_class`, 1 `agent_recorded_no_coverage`. Only gap 1 is an unexecuted test; the other six are agents that never wrote a coverage row. In the app, six of the seven `not_run` rows have an **empty surface** and the seventh duplicates the needs-review row. "Complete the 7 gaps" would mostly re-derive bookkeeping.
2. **"4 of 12" is not a profile result.** The 12 rows are 5 Strix coverage entries + 7 gaps. The profile needs `required_identities=2` and invoice fixtures; the run had `accounts: []`. It proved the adapter, not the access-control profile.
3. **Gap 1's blocker was tooling, not the target:** every sandbox request returned a 9,088-byte Caido error page. No `http_exchange` evidence can exist until that works.
4. **`ingest_state=partial` is structural, not historical.** `ArtifactBundle.status` returns `partial` whenever anything is missing, and a clean 1.7.1 run never writes `vulnerabilities.json`. Re-ingest will not fix it; the backlog item is mis-scoped.
5. **The sandbox is on the default bridge today** (nothing sets `STRIX_DOCKER_SANDBOX_NETWORK`), always gets `NET_ADMIN`/`NET_RAW` and `host.docker.internal → host-gateway`, and `:8501` is published on `0.0.0.0` — so the sandbox can already reach it, plus ~13 other stacks on the same daemon.

## Key technical answers

- **Isolation:** constrainable, but no drop-in. `STRIX_DOCKER_SANDBOX_NETWORK` is real in 1.7.1 (byte-identical to the v1.7.1 tag) yet **undocumented**, and setting it alone deletes port publishing — Docker blocks cross-bridge traffic except via published ports, so the worker would lose the sandbox's Caido proxy. Every viable option needs a compose change plus a root-level host rule, and `DOCKER-USER` won't cover host-published ports because container→host is INPUT. `ufw` is out (Docker bypasses it). A forward proxy is not plumbable (Strix hardcodes the proxy env to in-sandbox Caido). Only a dedicated VM removes the socket from the shared host.
- **Next target:** the synthetic lab, not `:8501`. BoxBox Replay is "no account" and has no login surface, so API1/API5 have no subject; the lab ships 6 accounts across 3 tenants, owned invoices, an export, a two-actor approval, and the exact routes the profile declares.
- **npm:** GHSA-fc5q-39xc-vjpf / CVE-2026-112366 has `first_patched_version: null`; `picomatch@4.0.7` **is** the latest; Vite 8 still depends on `^4.0.7`. No upgrade clears it — only a downgrade to Vite 6.2.7, which npm proposes. Runtime is static nginx, Node is build-stage only. Documented dev-only deferral, gate stays red, re-check trigger `picomatch > 4.0.7` (already accepted by `^4.0.7`).

Also flagged: `--max-budget` is inert (`cost = 0.0` for 7.9M tokens), and the run's 37m 6s was ~29m of bring-up before the first model turn.

Skills used: none of the listed skills matched a read-only research task; project policy files (`AGENT_RULES`, `SECURITY_STANDARDS`) governed instead. No secrets read; `.env.live` untouched.


## Links

- Back to [[buktirilis Index]]
