---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A13036c55-83d7-44d4-a4d2-afe3093abd3f%3Adelegate-task%3A76511214-833e-4422-8eac-ce9eff184d72"
project: "t3-workflow"
status: "failed"
settled: true
settled_at: "2026-11-30T16:06:12.906Z"
provider: "pi"
created: "2026-11-30T16:03:45.343Z"
updated: "2026-12-07T16:06:42.807Z"
source: "t3"
generated: true
---

# Production-readiness research: remaining work

- Project: [[t3-workflow Index]]
- Status: `failed`
- Harness: `pi`

## Transcript

### 2026-11-30 16:03 · user

Act as the research sub-agent for this task.

You are doing read-only research for t3-workflow at /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow (shared checkout, HEAD df9d92a, clean). Do not commit, push, or change source code. You may create exactly one Markdown note: `docs/production-readiness-research.md`. Return a short summary plus the path.

Question: after the recent hardening (nonce CSP, in-memory rate limits, attachment preview, security docs), what material work actually remains before calling this production-ready for a single-user tailnet control plane, and is the answer “nothing left” defensible?

Method:
1. Read the repo’s own contract and current state: README.md, AGENTS.md, docs/security.md, docs/security-hardening-plan.md, docs/operations.md, docs/installation.md, docs/architecture.md, docs/verification-assumptions.md, CHANGELOG.md, board/server.py, watcher.py, tickets/store.py, tests/test_board.py, Makefile.
2. Find unresolved gaps that are evidenced in the repo (TODO/FIXME, documented residual risks, missing CI coverage, destructive-only operations, monolithic files, shell execution trust, test discovery, backup/restore, single-process assumptions). Do not invent work.
3. Check the key claims against primary sources, not blog summaries. Use official/primary docs where possible: Python 3.12 `http.server` / `ThreadingHTTPServer` documentation, W3C CSP Level 3 (nonce and style-src), OWASP ASVS or Cheat Sheets, T3 Code’s official repository/README, Git documentation on history rewrite, and the vendored Cytoscape license/version. Cite exact URL + section for every external claim. Clearly mark repo-code claims with file:line.
4. Produce a prioritized recommendation list: P0 must fix before exposure; P1 should fix before broader use; P2 worthwhile; P3 defer. For each: concrete evidence, impact, smallest safe action, and whether it needs destructive operations or new dependencies. Explicitly separate “already done” from “remaining”.
5. Give a direct verdict on the question: is there anything material left? If the only remaining items are optional polish or destructive history cleanup, say so; if there are real correctness/security gaps, name them.

Write `docs/production-readiness-research.md` in the same English, citation-heavy style as `docs/backlink-ux-research.md` and `docs/verification-assumptions.md`. Include a “Sources” section with exact URLs. Do not duplicate the entire security threat model; link to it. Keep it under ~250 lines. Ensure every external claim has a citation and every repo claim has a file path/line reference.

### 2026-11-30 16:03 · assistant

I'll research this systematically. Starting with the repo's own contract and current state.


## Links

- Back to [[t3-workflow Index]]
