---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ab608381d-787e-4563-8098-7f9a3debb17e%3Adelegate-task%3A2deda16e-6460-4b43-8930-c112c3e92d05"
project: "boxbox-replay"
status: "completed"
settled: true
settled_at: "2026-11-28T02:28:58.748Z"
provider: "pi"
created: "2026-11-28T02:28:02.672Z"
updated: "2026-12-05T02:29:09.126Z"
source: "t3"
generated: true
---

# Standards review: v4.7.6..HEAD

- Project: [[boxbox-replay Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 02:28 · user

Act as the review sub-agent for this task.

Run the Standards axis of a two-axis code review, read-only. Do not edit, commit, or push.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/boxbox-replay
Fixed point: v4.7.6
Diff command: git diff v4.7.6...HEAD
Commits: 3b6b916 fix(web): allow Cloudflare Web Analytics in CSP; 701d2e0 fix(deploy): preserve client IP behind Cloudflare tunnel

Standards sources:
- .claude/CODING_STANDARDS.md
- .claude/SECURITY_STANDARDS.md
- .claude/AGENT_RULES.md
- CONTRIBUTING.md

Smell baseline (apply as judgement calls, repo standards override):
- Mysterious Name: name doesn't reveal what it does/holds -> rename.
- Duplicated Code: same logic shape in more than one hunk/file -> extract shared shape.
- Feature Envy: method reaches into another object's data more than its own -> move method.
- Data Clumps: same fields/params travel together -> bundle into a type.
- Primitive Obsession: primitive/string standing in for a domain concept -> small type.
- Repeated Switches: same switch/if-cascade on same type recurs -> polymorphism/shared map.
- Shotgun Surgery: one logical change forces scattered edits -> gather together.
- Divergent Change: one file edited for unrelated reasons -> split.
- Speculative Generality: abstraction for needs spec doesn't have -> delete/inline.
- Message Chains: long a.b().c().d() navigation -> hide walk.
- Middle Man: class/function mostly delegates -> cut it.
- Refused Bequest: subclass ignores most inherited behavior -> composition.

Report per relevant file/hunk: (a) every place the diff violates a documented standard, citing file + rule; (b) any baseline smell, naming it and quoting the hunk. Distinguish hard violations from judgement calls. Skip tooling-enforced issues. Under 400 words. Focus on the changed lines in web/nginx.conf, web/security-headers.conf, docs/CLOUDFLARE_TUNNEL.md, docs/DEPLOYMENT.md.

### 2026-11-28 02:28 · assistant

I'll start by reading the standards sources and the diff.

### 2026-11-28 02:28 · assistant

**Standards review — `git diff v4.7.6...HEAD`** (read-only; no edits)

### Hard violations

**1. Both `fix(` commits ship no regression test** — `CODING_STANDARDS.md` §Testing ("Every bug fix has a regression test"), `SECURITY_STANDARDS.md` §1 ("Security-relevant behavior has tests incl. negative cases"), `CONTRIBUTING.md:26`.
`git log --name-only` shows only 4 files touched; no `tests/`, no `web/src/**/*.test.tsx`. Test counts unchanged (97 pytest / 109 vitest). Both hunks *are* security-relevant: a CSP allow-list and a trusted-proxy decision. Minimum: assert the served CSP contains `static.cloudflareinsights.com`; assert the API ignores `CF-Connecting-IP` when `X-Real-IP` is absent.

**2. CSP widening with no decision record** — `CODING_STANDARDS.md` §Documentation ("Non-obvious decisions get a short *why* comment plus a `DECISIONS_LOG.md` entry"), `SECURITY_STANDARDS.md` header ("Never weaken without user approval"). `security-headers.conf:1` adds a third-party `script-src` origin; `DECISIONS_LOG.md` only has D21 (line 295), predating this. No `.claude/state/` update either — `AGENT_RULES.md:52-54` (wrap-up) skipped by both commits.

### Judgement calls

**Shotgun Surgery / Data Clumps — trusted-proxy set now lives in two disagreeing places.** `nginx.conf:4-9` trusts loopback + `172.16.0.0/12`; uvicorn's `FORWARDED_ALLOW_IPS` defaults to `127.0.0.1,::1`, which excludes the bridge hop nginx uses. Change the topology and two scattered edits are needed, one silently degrading. Worth a `docs/DEPLOYMENT.md` line naming both knobs.

**New untrusted input at a boundary** — `nginx.conf:35`:
```
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
```
`$proxy_add_x_forwarded_for` *appends* whatever the client sent, so attacker-controlled values reach the API; `api/main.py:43` splits on the first comma and would key the AI limiter on it if `X-Real-IP` were ever missing (it is always set today, so latent). `SECURITY_STANDARDS.md` §5 ("validate at boundary"). Overwrite instead: `proxy_set_header X-Forwarded-For $boxbox_client_ip;`.

**Infrastructure identifiers committed** — `docs/CLOUDFLARE_TUNNEL.md:7,10,37,102`: tunnel UUID, `ssh-homelab.kelanach.xyz`, and tailnet IP `100.124.184.116` (duplicated) in a repo whose `CONTRIBUTING.md:51` says private credentials must never appear in a diff. Not a credential per `SECURITY_STANDARDS.md` §3, so judgement only — referring to the tunnel by name would suffice.

**Smaller notes:** `nginx.conf:8` hand-rolled CIDR-as-regex — acceptable (no `geo` CIDR in OSS nginx), and the comment already gives the *why*; naming (`$boxbox_trust_cf`, `$boxbox_client_ip`) is clear, no violations. `docs/DEPLOYMENT.md` correctly cross-links rather than duplicating.

**Net:** standards-clean config, but the repo's own "every fix has a test" and "log the decision" rules were skipped twice.


## Links

- Back to [[boxbox-replay Index]]
