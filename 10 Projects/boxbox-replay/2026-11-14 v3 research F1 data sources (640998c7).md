---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A11fd6e34-90b5-4787-bc53-988b8c9fcf48%3Adelegate-task%3A640998c7-5fa8-4fd8-8426-3f9ad1d94907"
project: "boxbox-replay"
status: "interrupted"
settled: true
settled_at: "2026-11-14T08:39:35.542Z"
provider: "opencode"
created: "2026-11-14T08:21:56.340Z"
updated: "2026-11-21T08:40:30.686Z"
source: "t3"
generated: true
---

# v3 research: F1 data sources

- Project: [[boxbox-replay Index]]
- Status: `interrupted`
- Harness: `opencode`

## Transcript

### 2026-11-14 08:21 · user

Research the current (2026) data-source landscape for a Formula 1 telemetry visualization web app. Use web search and fetch primary sources only (official docs, GitHub repos, API docs) and cite every claim with a URL. Do not speculate; if a fact cannot be verified, say so.

Cover:
1. OpenF1 (openf1.org, api.openf1.org/v1): all v1 endpoints and what each returns; data available (sessions, meetings, drivers, laps, car_data, location, position, intervals, stints, pit, weather, team_radio, race_control, overtakes, result, championship_drivers/teams); rate limits; auth; licence/terms; historical vs live; pricing tiers; current status in 2026. Note any endpoints added since 2023.
2. Jolpica-F1 (jolpica-f1.com, GitHub jolpica/jolpica-f1): endpoints, coverage (seasons from 1950?), rate limits, licence (CC BY-NC-SA?), current status, how it compares to Ergast (which was retired in 2025).
3. FastF1 Python library: what it provides (telemetry, track maps, tyre data, weather, track limits, position, corner detection), what data sources it uses, licence, server-side usability, limitations and licensing caveats.
4. Official F1 timing / F1 API / F1 TV: what is available, paid/licensed, any public endpoints.
5. Other usable sources: F1.com, Pirelli, Wikipedia/DBpedia, Kaggle datasets, f1data.dev, ergast alternatives, GitHub datasets, AWS/OpenF1 mirrors.
6. For each source: exact data available (lap times, sectors, telemetry, tyre compounds, pit stops, race control, weather, positions, results, standings, driver info, track geometry), update cadence, free/paid, licence.

Return a detailed structured report with URLs and exact facts. Also write it to /tmp/opencode/v3-sources-data.md. Note anything that changed in 2025-2026.


## Links

- Back to [[boxbox-replay Index]]
