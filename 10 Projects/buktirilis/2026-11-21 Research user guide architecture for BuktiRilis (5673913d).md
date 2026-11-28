---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ac45d81dc-7913-4f5e-a1e0-dde8815e3bf0%3Adelegate-task%3A5673913d-2db1-406a-b0bf-a124b1f9e584"
project: "buktirilis"
status: "completed"
settled: true
settled_at: "2026-11-21T01:47:01.711Z"
provider: "pi"
created: "2026-11-21T01:11:32.968Z"
updated: "2026-11-28T01:47:19.332Z"
source: "t3"
generated: true
---

# Research user guide architecture for BuktiRilis

- Project: [[buktirilis Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-21 01:11 · user

Act as the research sub-agent for this task.

Research the best documentation architecture for BuktiRilis user-facing end-to-end usage guidance. READ-ONLY: do not edit code, dependencies, tests, or deployment; write only the research note described below.

Repository: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/buktirilis

Context: React 19 + React Router 7 + Vite 7 app, no Markdown renderer dependency. Existing docs are in docs/*.md. Installation/deployment docs already exist separately (docs/deploying-elsewhere.md, docs/monodeploy.md, README). The app has Projects, Runs, Settings, Admin, build/finding/report pages. Most users reach the app after deployment at http://100.124.184.116:8088. The user wants a proper end-to-end user guide covering the whole workflow from a user's perspective, separate from installation, and accessible in the web pages so users can debug in place after deployment. They ask whether docs-only, web-only, or both is best.

Answer these with primary sources and repo evidence:
1. Should the canonical guide be Markdown-only, in-app-only, or a single source feeding both? Choose one and justify it against docs drift, maintenance, accessibility, searchability, offline/deployment, and user context.
2. If an in-app guide is recommended, what is the least-risk implementation in this repo: structured TS content, Markdown imported with Vite ?raw plus a safe renderer, a static HTML page, or another approach? Account for React Router, the existing design system, no new dependency if possible, and sanitization.
3. What exact information architecture should the guide use for this app's workflow: install vs use separation, quickstart, project/build creation, target policy, identities, preflight, live run, monitoring, findings/evidence, retest, comparison, exports, roles/admin, troubleshooting, and known limits. Cite the repo's actual routes/pages/API semantics so the guide is not generic.
4. How should the guide stay accurate when the app changes? Propose a lightweight single-source or validation mechanism (for example, tests that assert route/label coverage, or a content module shared by web and docs) that does not create a dependency or heavy build step.
5. Accessibility and UX: what navigation, heading structure, in-page anchors, code/table treatment, and mobile behavior should the in-app guide use? Cite WCAG/WAI/React Router/Vite docs where relevant.

Primary sources to use: Diátaxis (diataxis.fr), W3C WAI / WCAG 2.2, React Router official docs, Vite official docs, the repo's existing `docs/*.md`, `web/src/*`, `web/src/pages/*`, `web/src/AppShell.tsx`, `web/src/styles.css`, `web/e2e/*`, and any existing README links. Do not cite blog posts as owners of facts.

Output: docs/research/2026-11-20-user-guide-architecture.md, matching the existing docs/research convention. Include a short verdict, an evidence table with primary-source URLs/local paths, a comparison of options, the recommended architecture, a proposed page/section outline, the accuracy mechanism, and what remains unverified. Keep it implementation-ready for a TypeScript/React engineer. Do not commit. Do not read .env, .env.live, credentials, or print secrets. Do not start scans or mutate containers.

### 2026-11-21 01:11 · assistant

I'll start by loading required project context and verifying the repo state before researching.

### 2026-11-21 01:36 · assistant

I have enough repo and primary-source evidence. Writing the research note now.

### 2026-11-21 01:46 · assistant

Research note written.

**File:** `docs/research/2026-11-20-user-guide-architecture.md` (554 lines, only file created; no code, deps, tests, deployment, or state files touched, nothing committed).

**Verdict in one line:** one canonical Markdown source under `web/src/content/guide/*.md`, rendered twice — by a dependency-free in-repo parser inside the SPA, and natively by GitHub — with `docs/user-guide.md` as a pointer, not a copy.

**Key findings with the strongest repo evidence**
- **Docs-only is disqualified by the build, not by taste:** the web image is built from `./web` (`compose.yaml:78`, `web/Dockerfile`), so `docs/` can never reach the deployed SPA without a deployment change.
- **Least-risk in-app path:** Vite `?raw` + `import.meta.glob` (`query: '?raw', eager: true`) + a constrained parser producing React elements. No new dependency, no `dangerouslySetInnerHTML`, no CSP conflict (`script-src 'self'`), and deep links already work via nginx's `index.html` fallback.
- **`ScrollRestoration` is not usable here:** hash scrolling lives in that separate data-router component, and it injects an inline script the deployment CSP forbids. The note specifies a small `location.hash` effect instead.
- **Accessibility specifics the repo forces:** the sticky 56 px top bar with zero `scroll-margin` rules, `Section`'s `useId` heading ids, and `Tabs` rendering only the active panel (so guide content must not use tabs).
- **Real drift traps captured:** two different "Settings", two "Runs", no top-level "Builds", demo/live being a deployment mode rather than a wizard field, exports gated on completion, coverage counting planned checks, and operator-only verdict acceptance (the Admin page copy contradicts the server guard).
- **Accuracy mechanism:** `manifest.ts` + `anchors.ts` (routes, UI labels and their source files) + Playwright content checks (orphans, parse problems, heading ranks, anchor resolution, route/label coverage, size budget, no IPs/dead links) + browser checks (axe, 320/390 px reflow, focus/obscured-heading, `document.title`), plus one Definition-of-Done line. No new test runner or build step.

**Proposed guide:** 16 pages in five groups, with the full H2/anchor outline, a page template, and the install-vs-use boundary (bootstrap CLI is the single operator exception).

**Skills used:** `research` (primary-source discipline, existing `docs/research` convention). No state wrap-up writes were made because the task explicitly scoped output to the research note only.

**Unverified:** no prototype was built, so parser size, bundle size, and effort are estimates; Playwright importing the pure parser and the hash/focus behaviour under `BrowserRouter` were not executed; the site `diataxis.fr` returned 429, so Diátaxis claims were verified against its own source repository instead.


## Links

- Back to [[buktirilis Index]]
