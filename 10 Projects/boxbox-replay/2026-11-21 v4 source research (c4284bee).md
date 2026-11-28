---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Aa4262636-431c-4d06-aa5c-9141965b45da%3Adelegate-task%3Ac4284bee-63c7-4cf8-85a6-6995ef438ff1"
project: "boxbox-replay"
status: "completed"
settled: true
settled_at: "2026-11-21T02:58:52.585Z"
provider: "pi"
created: "2026-11-21T02:31:27.921Z"
updated: "2026-11-28T02:59:29.746Z"
source: "t3"
generated: true
---

# v4 source research

- Project: [[boxbox-replay Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-21 02:31 · user

Act as the research sub-agent for this task.

Research only. Do not implement code or change app files. Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/boxbox-replay.

Goal: verify primary-source facts for a v4 3D replay + local racing game plan. Write a single Markdown note to docs/V4_RESEARCH_SOURCES.md, citing each claim with its source URL (official docs/source code first, not blog summaries). Do not touch any other file.

Questions to answer:
1. OpenF1 API docs: what exactly are `location` x/y/z units/coordinate frame, `pit` endpoint fields (`date`, `lane_duration`, `pit_duration`, `stop_duration`) semantics, `session_result` DNF/DNS/DSQ fields, `race_control` categories/messages, and whether pit-lane positions are included in `location` telemetry. Quote/link the official docs or schema/source.
2. OpenF1 rate limits and license; note any constraints.
3. Jolpica/Ergast: how to fetch final driver and constructor standings for a completed season, the response shape, and the license/attribution requirement. Official docs/repo only.
4. three.js official docs: recommended techniques for a 20-car scene at 60fps (instancing, low-poly meshes, sprite labels, shadows) and any documented caveats. Only official three.js docs.
5. Motorsport Manager UI reference: use the official game/Steam page or official screenshots only; describe 3-5 interaction/layout patterns useful for a race-management game (no asset copying, no proprietary files). If no official source is reachable, say so rather than guess.
6. Any official F1/OpenF1 statement on historical telemetry coverage start year.

Output format: sections, bullets, each bullet ending with [source](url), plus a "What this means for v4" section separating facts from design choices. Mark anything unverified as UNVERIFIED. Keep it under ~250 lines.

### 2026-11-21 02:31 · assistant

I'll start by checking the repo state and existing docs, then research each question against primary sources.

### 2026-11-21 02:31 · assistant

Existing v3 docs may already cite some sources. Let me check them and the codebase's current OpenF1 assumptions.

### 2026-11-21 02:32 · assistant

Need web access for primary sources. Let me check what's available.

### 2026-11-21 02:32 · assistant

Both `web_fetch` and `curl` reach the net. Starting with OpenF1's official docs.

### 2026-11-21 02:32 · assistant

Got the Location schema. Now the Pit, Race control, Session result, and Position sections.

### 2026-11-21 02:32 · assistant

The API's OpenAPI spec only covers `/metrics`. Let me read the doc sections directly.

### 2026-11-21 02:33 · assistant

Docs don't mention rate limits. Checking the source and probing the data empirically.

### 2026-11-21 02:33 · assistant

Notable: pit-window samples never gap, and `z` differs wildly per circuit (187 at Monza vs 22266 at Las Vegas). Let me quantify scale for both seasons.

### 2026-11-21 02:34 · assistant

The repo itself notes coordinates are ~10× metres. `z` looks inconsistent across circuits — let me test against a high-altitude circuit to settle it.

### 2026-11-21 02:36 · assistant

Spa's z spread (1023) matches its real ~102 m elevation change if units are decimetres. Vegas 2025 is anomalous — let me isolate whether that's the circuit or the season.

### 2026-11-21 02:36 · assistant

Session 9877 is Mexico City 2025, not Vegas — my mislabel, and z≈2226 m matches its altitude. Let me confirm z's scale across years with Spa (known ~102 m climb).

### 2026-11-21 02:37 · assistant

z is decimetres (Vegas 600 m, Mexico 2226 m, Spa 366–468 m all match real altitude), but Spa 2025 shows a dead-flat z. One confirmation probe.

### 2026-11-21 02:37 · assistant

Data facts for Q1 are solid. Now Q2 — the docs state no rate limit, so let me check the source for one.

### 2026-11-21 02:38 · assistant

A `slowapi` limiter is wired in. Let me find the actual limit value and any terms doc in the repo.

### 2026-11-21 02:38 · assistant

Found it in source. Let me confirm scope, then move to Jolpica.

### 2026-11-21 02:38 · assistant

Rate limit is a catch-all: 30 req / 10 s per IP. Now Jolpica standings docs + terms.

### 2026-11-21 02:39 · assistant

Confirmed. Let me verify the live response shape for a completed season.

### 2026-11-21 02:39 · assistant

Now three.js official docs — the manual pages (static) plus API sources.

### 2026-11-21 02:41 · assistant

three.js docs are generated from JSDoc in source now. Let me verify that and find the manual's loader.

### 2026-11-21 02:42 · assistant

Documented caveat found: sprites don't cast shadows. Now shadow-map specifics.

### 2026-11-21 02:43 · assistant

Got the official manual page source. Let me extract its claims.

### 2026-11-21 02:43 · assistant

Q6 confirmed empirically: 2022 returns 404, 2023 returns 118 sessions from February. Now official Motorsport Manager screenshots for the UI patterns.

### 2026-11-21 02:45 · assistant

Official UI evidence is good. One more for race-day layout.

### 2026-11-21 02:47 · assistant

Excellent race-HUD evidence. Last fetch: the official shadows manual page.

### 2026-11-21 02:50 · assistant

All facts verified. Writing the note.

### 2026-11-21 02:52 · assistant

Let me verify the output and fix any typos.

### 2026-11-21 02:54 · assistant

Default page confirmed (limit 30 ≥ 24 drivers). Let me give the two repo-local citations proper links.

### 2026-11-21 02:58 · assistant

Done. Wrote `docs/V4_RESEARCH_SOURCES.md` (192 lines, 106 bullets, every bullet sourced). No other file touched.

## Findings that change the v4 plan

**`/location` has no documented units.** OpenF1 only says "3D Cartesian" with an arbitrary origin. I measured ~0.1 m/unit (a 100 s Monza trace is 52,977 units, which only reconciles with real lap distance at decimetres) — the repo already assumes this at `analysis.py:92`.

**`z` is mostly elevation but not trustworthy as-is.** It matches real relief in 0.1 m units (Spa spread 1024 ≈ its ~102 m climb; Mexico ≈2226 m vs ~2240 m actual; Vegas 600–616 m vs ~610 m). But its zero moves between seasons at the same circuit (Monza 176–230 in 2023 vs 1842–1967 in 2024), and Spa 2025 returned **456 frozen rows** (x span 0, z constant). `analysis.py:77`'s "z is elevation" is only *relatively* true.

**Pit lane is already in `/location`** — 151 samples with no gap through a 22.2 s transit. No new endpoint needed. But `/pit.date` doesn't mark the stop: at Mexico City 2025 the car was still at racing speed on that timestamp and stationary ~15 s later, so `date` behaves like pit-lane entry (UNVERIFIED upstream).

**The real OpenF1 rate limit isn't in the docs** — it's in source: `@rate_limiter.limit("30/10seconds")` on the catch-all route. A cold 20-car build fits.

**three.js gives levers, not an fps promise.** Instancing reduces draw calls; merged static geometry is documented with the exact caveat we need ("no longer easy to move any part that was previously separate") — so merge the track, never the cars. Sprites **never cast shadows** (`castShadow` is a no-op). Shadows are off by default and cost memory/compute per `mapSize`.

**Historically, 2023 is a hard floor** — `/v1/sessions?year=2022` returns HTTP 404, not an empty list, and 2023 starts at pre-season testing (2023-02-23, key 7763). Coverage is per-endpoint: `stop_duration` only from 2024 US GP; lap segments never in races.

**Jolpica is settled:** `/ergast/f1/{season}/driverstandings/` and `/constructorstandings/`, one request each (default page limit 30 ≥ 24 drivers), CC BY-NC-SA 4.0, custom User-Agent required, 4/s and 500/h.

**Motorsport Manager UI** was reachable via Steam (app 415200), and I read four official screenshots rather than guessing. The most useful pattern for us: labels are *selective* — two cars get floating plates while all 20 stay as numbered minimap dots — plus a first-class transport bar (`x2/x4/x12`, lap counter).

Two notes: `docs/V4_PLAN.md` and `docs/V4_RESEARCH.md` appeared and were committed by another process mid-session (commit `6086bb7`); I left them alone. And the four "UNVERIFIED" items are flagged in the note rather than smoothed over — units/axis convention, `/pit.date` instant, whether CC BY-NC-SA covers served data (not just the repo), and the frozen-row cause.


## Links

- Back to [[boxbox-replay Index]]
