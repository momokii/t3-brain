---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ab608381d-787e-4563-8098-7f9a3debb17e%3Adelegate-task%3A382620ab-0b89-4f77-8e2a-d6ef9dd887b0"
project: "boxbox-replay"
status: "completed"
settled: true
settled_at: "2026-11-28T02:30:45.109Z"
provider: "pi"
created: "2026-11-28T02:28:02.805Z"
updated: "2026-12-05T02:31:09.184Z"
source: "t3"
generated: true
---

# Spec review: v4.7.6..HEAD

- Project: [[boxbox-replay Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 02:28 · user

Act as the review sub-agent for this task.

Run the Spec axis of a two-axis code review, read-only. Do not edit, commit, or push.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/boxbox-replay
Fixed point: v4.7.6
Diff command: git diff v4.7.6...HEAD
Commits: 3b6b916 fix(web): allow Cloudflare Web Analytics in CSP; 701d2e0 fix(deploy): preserve client IP behind Cloudflare tunnel

Spec sources (read both):
- docs/CLOUDFLARE_TUNNEL.md
- docs/DEPLOYMENT.md

Report: (a) requirements the spec asked for that are missing or partial; (b) behaviour in the diff that wasn't asked for (scope creep); (c) requirements that look implemented but where the implementation looks wrong. Quote the spec line for each finding. Under 400 words.

### 2026-11-28 02:28 · assistant

I'll start by reading the spec sources and examining the diff.

### 2026-11-28 02:30 · assistant

**Spec axis — v4.7.6...HEAD (3b6b916, 701d2e0)**

Caveat: `docs/CLOUDFLARE_TUNNEL.md` is *new* in this diff (`git cat-file -e v4.7.6:docs/CLOUDFLARE_TUNNEL.md` → missing), so spec↔code agreement is partly self-asserted.

### (a) Missing / partial

1. Partial — "*trusts `CF-Connecting-IP` **only** when nginx sees the request from Docker's bridge gateway (`172.16.0.0/12`) or loopback*". The map trusts the whole /12, not the gateway. Verified live: gateway is `172.23.0.1`, web `.3`, api `.2` — so any container on `boxbox-replay_default` is also trusted. Trusting `127.0.0.1`/`::1` buys nothing: host traffic already arrives as `172.23.0.1` (confirmed via `docker compose logs web` for `127.0.0.1:8501`, `[::1]:8501`; the Tailscale path correctly kept `100.124.184.116`).
2. Partial — "*The only required Cloudflare change…*" aside, the range is hardcoded to Docker's *first* pool. Docker falls back to `192.168.0.0/16` when 172.17–31 are exhausted; on such a host the fix silently reverts to the exact bug described ("*every Cloudflare visitor … shares one 3/min + 20/hour bucket*"), with no warning or doc note.
3. Missing — no verification of the actual requirement. The spec's test block checks only `/api/healthz` and CSP presence; nothing proves visitors get distinct buckets, and no code path exposes the resolved key. Zero tests added (repo has 97 pytest / 109 vitest; none touch nginx or CSP).

### (b) Scope creep

`proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;` — unasked. The spec only says "*the API's per-client AI limiter keys on `X-Real-IP`*". `$proxy_add_x_forwarded_for` *appends* to the client-supplied header, forwarding the unsanitised value the map exists to reject. Inert today only because `_ai_client_key` prefers X-Real-IP (`api/main.py:39-45`).

### (c) Implemented but looks wrong

1. That same XFF line contradicts "*Only trust `CF-Connecting-IP` on that internal hop*" — it re-exposes a spoofable client header to the API, which would use it if X-Real-IP were ever absent. Use `$boxbox_client_ip`.
2. `~^1:.+$` accepts *any* non-empty `CF-Connecting-IP`, unvalidated as an IP. A co-tenant container or same-host process (inside the trusted /12) can mint unlimited distinct limiter keys — the bypass the change is meant to close.
3. Spec: "*Requests: `10` per `1 minute` … the app already enforces 3/min + 20/hour per client and 6/min shared*". A per-client WAF ceiling of 10/min sits above the app's 3/min, so it never fires for one client, while the 6/min shared limiter throttles everyone first — "*the outer limit, not a replacement*" doesn't hold.

CSP change matches its spec line exactly (`static.cloudflareinsights.com` → `script-src`, `cloudflareinsights.com` → `connect-src`). `nginx -t` accepts the new `map` blocks.

Skills used: `code-review` (Spec axis only).


## Links

- Back to [[boxbox-replay Index]]
