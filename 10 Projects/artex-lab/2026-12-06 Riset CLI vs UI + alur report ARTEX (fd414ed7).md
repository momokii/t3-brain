---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A18bb9344-6c8c-45b6-8878-263e93bdadfa%3Adelegate-task%3Afd414ed7-269a-4f02-896b-b9c7a994414d"
project: "artex-lab"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-06T01:30:39.870Z"
updated: "2026-12-06T01:38:04.642Z"
source: "t3"
generated: true
---

# Riset CLI vs UI + alur report ARTEX

- Project: [[artex-lab Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-06 01:30 · user

Act as the research sub-agent for this task.

Riset, hanya baca tulis file riset. Jangan menyentuh ~/cybersec/artex-lab, jangan jalankan docker, jangan baca .env, jangan pakai API key, jangan commit.

Pertanyaan: untuk ARTEX v0.7.1 (BaaRai community continuation), bagaimana sebenarnya antarmuka yang didukung — UI web, HTTP API, atau CLI untuk menjalankan task? Dan bagaimana alur report-nya: apakah report otomatis masuk ke dashboard ARTEX sendiri, dan apakah ada jalur ke dashboard eksternal (Grafana/Prometheus/OpenTelemetry)?

Fakta yang SUDAH saya buktikan dari source di /home/kelanach/cybersec/artex-lab/artex (pakai sebagai titik awal, jangan diulang):
- binari `cmd/artex` hanya punya flag server: -addr, -data, -proxy, -exec-uid, -exec-gid, -shared-browser, -dev-no-isolation, -rotate-secrets. Tidak ada subcommand (tidak ada os.Args[1] switch).
- binari lain: artex-runner, artex-egress-proxy, artex-exec-wrap, artex-archive-check — semuanya infrastruktur, bukan task runner.
- Task dibuat lewat HTTP: POST /api/tasks, scope lewat POST /api/tasks/{id}/scope, kontrol lewat POST /api/tasks/{id}/control.
- Ada GET /api/exploration/findings/export dengan parameter format (selected|all|filtered).
- Tidak ada handler /metrics di server (grep kosong).

Yang harus kamu cari dari sumber primer (dokumen repo + kode, dan docs resmi kalau ada):
1. Apakah ADA cara resmi menjalankan task tanpa UI — misalnya flag CLI, dokumentasi API-only, `artex run`, docker run sekali jalan, atau contoh curl di README/docs. Sebutkan file + baris.
2. Format export findings: nilai `format` apa saja (csv/json/markdown?), dan apakah report akhir (report writer agent) tersimpan sebagai file di data/ atau hanya di DB.
3. Apakah findings otomatis muncul di dashboard UI (tabel findings, stats, groups) — buktikan dari handler/route + skema DB, bukan asumsi.
4. Apakah ada integrasi metrik/dashboard eksternal: Prometheus, OpenTelemetry, Grafana, webhook, syslog, export berkala, atau API yang cocok untuk di-scrape Grafana. Kalau tidak ada, nyatakan tegas "tidak ada di v0.7.1" dan sebutkan apa yang paling dekat (mis. endpoint JSON yang bisa di-poll).
5. Apakah ada dokumentasi tentang deployment on-premise (docs/OPS.md, docs/local-systemd-deployment.md, README bagian deployment) yang menyebut cara laporan dikonsumsi/diarsipkan.

Output: satu file Markdown di /home/kelanach/cybersec/research/artex-cli-vs-ui-dan-reporting-2026-12-05.md, gaya sama dengan artex-2026-12-03.md (ringkasan, fakta primer bertanda sumber file:baris atau URL, penilaian, rekomendasi). Tiap klaim disertai sumber. Kalau sumber tidak menyebut, tulis "tidak disebutkan di sumber". Bahasa Indonesia, maksimal 250 baris.

### 2026-12-06 01:30 · assistant

I'll start by checking the research directory and the reference file style, then dig into the ARTEX source.

### 2026-12-06 01:37 · assistant

Selesai. File: `/home/kelanach/cybersec/research/artex-cli-vs-ui-dan-reporting-2026-12-05.md` (247 baris, 18,8 KB). `git status --porcelain` di checkout ARTEX bersih — tidak ada perubahan di sana; tidak menjalankan docker, tidak membuka `.env`, tidak memakai API key, tidak commit.

## Jawaban ringkas

**1. Antarmuka** — tidak ada CLI task. Hanya **HTTP API** (`/api/*`); UI web adalah klien API itu.
- `cmd/artex/main.go:111-128` flag server saja; `:92` mode argv satu-satunya = exec-shim.
- Backend bisa jalan tanpa UI (`docs/OPS.md:17-21`, `README.md:1023`; build non-`embedui` → route UI 404 di `server/server.go:1136-1138`), tapi tetap server.
- **Ada jalur headless yang terbukti jalan**, bukan dokumentasi produk: `scripts/benchmark/run_bench.py:58-93` (`mint_jwt` dari `jwt.key`), `:137-172` (`POST /api/companies` + `POST /api/tasks`), `:175-200` (poll `GET /api/tasks/{id}` → `GET /api/exploration/findings?task=`); kontrak env di `scripts/benchmark/README.md:63-72`.
- Task auto-start setelah dibuat (`server/server.go:1968-1969`). Tidak ada `docker run` sekali-jalan; tidak ada OpenAPI/Swagger; auth hanya JWT 7 hari (`server/auth.go:31`), tanpa API key.

**2. Export findings** — 4 format, semuanya HTTP download, tanpa penjadwalan (`server/server.go:2583-2676`): `md-single`, `md-zip` (+ body bukti traffic), `csv`, `json`; `scope=selected|all|filtered`. `md` menyertakan report detail (`report/findings.go:90`), CSV tidak.

**3. Report disimpan di DB** — `findings.report` (`db/schema.sql:1222`), ditulis `update_finding_report` (`db/finding_traffic.go:716`); report level task dirender on-demand di `GET /api/report` (`server/server.go:4741-4781`, tanpa persist). Tidak ada file report yang ditulis server ke `data/`.

**4. Findings otomatis di dashboard** — ya, dibuktikan jalur tulis → tabel → API → UI: `db/finding_traffic.go:442-443` (INSERT) + `:446-459` (event notifikasi di transaksi yang sama) → `server/server.go:920/923` → `web/.../findings/page.tsx`.

**5. Integrasi eksternal — tidak ada di v0.7.1.** Tidak ada `/metrics`, Prometheus, OTel, Grafana, StatsD, syslog, ekspor berkala. Paling dekat: generic webhook per-event (`notify/webhook.go:12-18,44-62`; realtime/digest 30 menit), endpoint JSON untuk di-poll (`/api/exploration/findings/stats`, `/api/stats`, `/api/tasks`), dan SSE activity per task.

**6. On-prem** — `docs/OPS.md:49-66` + `docs/local-systemd-deployment.md:1-187` hanya membahas backup DB/`data/`/`keys/`. Archive task = workspace `.tar.zst` (`docs/task-archive-storage.md:108-117`), bukan report, dan tanpa route unduh. Cara laporan dikonsumsi/diarsipkan secara operasional: **tidak disebutkan di sumber**.


## Links

- Back to [[artex-lab Index]]
