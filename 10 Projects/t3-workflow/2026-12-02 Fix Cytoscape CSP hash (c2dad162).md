---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A6f4bd00b-3148-43d1-abc9-ed72bf5b56cc%3Adelegate-task%3Ac2dad162-e914-433b-8ca5-117bc4c97e8f"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-02T01:44:57.216Z"
provider: "pi"
created: "2026-12-02T01:41:28.324Z"
updated: "2026-12-09T01:45:32.531Z"
source: "t3"
generated: true
---

# Fix Cytoscape CSP hash

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-02 01:41 · user

Act as the implementation sub-agent for this task.

Fix a concrete CSP finding found by the controller's browser smoke on the hardening branch.

Work from: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening

Finding:
`board/static/vendor/cytoscape.min.js:32` injects `<style id="__________cytoscape_stylesheet">` with `.__________cytoscape_container { position: relative; }` into `<head>`. Under the new strict `style-src 'self' 'nonce-…'`, Chrome reports:
"Applying inline style violates ... Content Security Policy directive 'style-src ...' ... hash ('sha256-pgvDUBa4IjFA2yuSJ2cqcyxmNYJMborsd0ORcRv9vw8=')" at cytoscape.min.js line 32. This is a real CSP violation on the Second Brain graph page.

Required:
- In `board/server.py`, add the exact SHA-256 hash `'sha256-pgvDUBa4IjFA2yuSJ2cqcyxmNYJMborsd0ORcRv9vw8='` to `style-src` (alongside `'self'` and the response nonce). Do NOT add `unsafe-inline`.
- Add a short comment naming the pinned Cytoscape stylesheet and that the hash is its exact inline text.
- Update `docs/security.md` and `docs/production-readiness-research.md` §3.12 to say the style policy is nonce + one exact vendor stylesheet hash, not nonce-only.
- Add a focused test asserting the CSP contains the vendor hash and still has no `unsafe-inline` in script/style.
- Run `python3 -m unittest tests.test_board -v` and `make check`.
- Commit a conventional fix commit. Do not change vendor JS, the graph layout, or unrelated files. No subagents.
- Append a report to:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/final-csp-fix-report.md

Report back ONLY: status, commit, one-line test summary, report path.

### 2026-12-02 01:41 · assistant

I'll start by examining the working directory and the relevant files.

### 2026-12-02 01:42 · assistant

Now update the tests (existing regex asserts nonce-only style-src, which the hash now legitimately extends) and add the focused test.

### 2026-12-02 01:42 · assistant

Now the docs.

### 2026-12-02 01:44 · assistant

The report path is gitignored, so I'll commit the code+docs first, then append the report with the commit SHA.

### 2026-12-02 01:44 · assistant

**Status:** complete.

**Commit:** `035fb59` — `fix(security): allow the pinned Cytoscape stylesheet by CSP hash` on `hardening/production-readiness` (4 files: `board/server.py`, `tests/test_board.py`, `docs/security.md`, `docs/production-readiness-research.md` §3.12). Hash verified byte-exact against the vendored file (`.__________cytoscape_container { position: relative; }` → `sha256-pgvDUBa4IjFA2yuSJ2cqcyxmNYJMborsd0ORcRv9vw8=`); no `unsafe-inline`, vendor JS untouched.

**Tests:** `python3 -m unittest tests.test_board -v` → 103 tests OK; `make check` → exit 0 (compileall + 27-test bridge suite + board/tickets/watcher suite).

**Report:** `/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/final-csp-fix-report.md`


## Links

- Back to [[t3-workflow Index]]
