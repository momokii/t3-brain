---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A6f4bd00b-3148-43d1-abc9-ed72bf5b56cc%3Adelegate-task%3A03a798fa-e4bc-405f-8433-f36f164f7c5a"
project: "t3-workflow"
status: "running"
settled: false
provider: "pi"
created: "2026-12-02T00:44:58.032Z"
updated: "2026-12-02T00:44:58.970Z"
source: "t3"
generated: true
---

# Implement Task 6: strict style CSP

- Project: [[t3-workflow Index]]
- Status: `running`
- Harness: `pi`

## Transcript

### 2026-12-02 00:44 · user

Act as the implementation sub-agent for this task.

You are implementing Task 6: Strict style CSP (remove the style unsafe-inline exception).

Read your task brief first — exact requirements:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-6-brief.md

Context: t3-workflow on branch hardening/production-readiness, Python 3.12 stdlib only. Tasks 1–5 are done, including the metrics routes. Work from:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening

Important: `board/static/index.html` has four `style=` occurrences (three static attributes and one approval-count chip built in JS). Convert all four to CSS classes so CSP can drop style `unsafe-inline`. Add the response nonce to the `<style>` tag in `_page`, keep it on every `<script>`, and set `style-src 'self' 'nonce-…'`. Do not add a dependency, CDN, or build step. Do not change visual semantics, layout, or colors.

Global constraints: tests hermetic; existing page markers/ids and all security headers preserved; no source changes outside the three named files; `make check` green; conventional commit. Do not spawn subagents.

TDD: extend `tests/test_board` CSP/marker tests first. Run `python3 -m unittest tests.test_board -v` and `make check`. A manual browser smoke is desirable but do not install Node/Playwright; if the existing environment makes it easy, run it, otherwise report that the controller will do the final browser smoke.

Report file:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/task-6-report.md

Report back ONLY: status, commits, one-line test summary, concerns, report path.


## Links

- Back to [[t3-workflow Index]]
