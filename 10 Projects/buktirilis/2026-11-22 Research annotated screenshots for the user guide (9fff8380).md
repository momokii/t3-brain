---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A6bfd55d7-1ca7-4768-aae3-6a337499402c%3Adelegate-task%3A9fff8380-ab35-4193-9541-2078bfbb8996"
project: "buktirilis"
status: "completed"
settled: true
settled_at: "2026-11-22T02:49:00.223Z"
provider: "pi"
created: "2026-11-22T02:12:47.542Z"
updated: "2026-11-29T02:49:39.605Z"
source: "t3"
generated: true
---

# Research annotated screenshots for the user guide

- Project: [[buktirilis Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-22 02:12 · user

Act as the research sub-agent for this task.

Research how to add useful, accessible, annotated product screenshots to the BuktiRilis user guide. READ-ONLY research: do not modify code, docs, assets, dependencies, tests, or deployment; write only the research note below.

Repository: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/buktirilis

Context: The guide is plain Markdown under web/src/content/guide/guide/, rendered by a dependency-free parser in the SPA at /guide and read on GitHub. It currently rejects images. The guide has 16 pages covering login, project setup, builds, runs, reports, findings, retests, comparison, exports, and troubleshooting. The UI is React 19/Vite, deployed at http://100.124.184.116:8088. The user wants proper screenshots with boxes/arrows/callouts where needed so users understand the workflow, not decorative stock images.

Answer with primary-source evidence:
1. What is the correct Markdown/HTML shape for a screenshot plus accessible alt text and a visible caption that works both in the app and on GitHub? Consider figure/caption semantics in Markdown, screen-reader behavior, and what GitHub actually renders. Cite CommonMark/GitHub docs and W3C WAI.
2. What annotation conventions genuinely improve comprehension (boxes, arrows, numbered callouts, crop, highlight) and what should be avoided? Cite W3C WAI complex-images guidance and reputable first-party usability guidance; separate evidence from opinion.
3. What image format/resolution should be used for UI screenshots at 1x/2x, light UI, sharp text, and mobile? Compare PNG vs WebP vs SVG; cover file size, zoom/retina, and annotation legibility. Cite official browser/image docs or Playwright screenshot docs.
4. How should the repo implement this without breaking single-source Markdown, CSP, responsive layout, or GitHub rendering? Consider images in web/public/guide, a strict Markdown figure grammar, alt/caption validation, width/height, lazy loading, and no external image hosts.
5. How should screenshots be produced repeatably without leaking real project/scan data? The app has demo/synthetic data but is currently deployed live. Propose a safe capture fixture/viewport/naming/cropping approach and an annotation workflow using existing local tools (Playwright, ImageMagick/Pillow, SVG overlays). Note privacy risks.
6. Which specific guide pages should get screenshots first (maximum comprehension per image), and what should each screenshot show/annotate? Keep the set small and high-value.

Inspect the current parser (`web/src/content/guide/parse.ts`), guide renderer, CSS, E2E tests, `docs/research/2026-11-20-user-guide-architecture.md`, and the running UI if useful. Do not read .env, .env.live, credentials, or print secrets. Do not run live scans or mutate containers.

Output: docs/research/2026-11-21-guide-screenshots.md, matching the existing research-note convention. Include: verdict, evidence table with primary-source URLs and local paths, a comparison of annotation techniques, the proposed Markdown grammar and rendering/validation changes, a screenshot capture/annotation runbook, a short prioritized page/image list, privacy rules, and what remains unverified. Cite every factual claim. Do not commit.

### 2026-11-22 02:12 · assistant

I'll start by loading the required project context and inspecting the guide implementation.

### 2026-11-22 02:48 · assistant

Research note written to:

`docs/research/2026-11-21-guide-screenshots.md`

**Key findings**
- GitHub’s live Markdown renderer **strips `<figure>`/`<figcaption>`**, keeps the image and caption text, and strips `loading`/`srcset` from bare `<img>`. The working cross-renderer shape is a plain Markdown image, a blank line, then a bold `**Figure N.**` caption paragraph.
- The single-source path constraint is decisive: GitHub resolves relative image paths from the Markdown file, while `/...` means repository root. Images should live under `web/src/content/guide/guide/images/` and be resolved in the SPA with Vite `?url`; `web/public/guide/...` creates two incompatible paths.
- Use PNG 1× plus `@2x` (760 CSS px content width, 2× capture). WebP is an optional app-only optimisation, not canonical, because GitHub’s documented image types exclude it. SVG is for diagrams/annotation authoring, not raster UI screenshots.
- Annotation: crop, outline, and 1–5 numbered callouts whose legend is in the real-text caption. Avoid baked sentences, colour-only coding, translucent washes, blurred redaction, device frames, and full-page captures.
- First five images: `where-things-live`, `queue-run` preflight, `read-report` overview, `retest` panel, `compare` selection/buckets.

**Verification**
- Only the research note was written; no code, assets, tests, deployment, containers, or other docs changed.
- No `.env`/credential file was read; no live scan or container mutation was performed.
- Local app stack was not usable, so no screenshots were produced; the GitHub rendering check used the public Markdown API with dummy content.
- No commit.

Skill: `research`.


## Links

- Back to [[buktirilis Index]]
