---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A890e62af-8a51-40bd-b35e-495b51e4d3bc%3Adelegate-task%3Ad2ca822e-1c32-4603-b20f-30446ecca309"
project: "artex-lab"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-09T15:04:05.935Z"
updated: "2026-12-09T15:42:21.134Z"
source: "t3"
generated: true
---

# Riset kenapa ARTEX timeout ~20 menit

- Project: [[artex-lab Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-09 15:04 · user

Act as the research sub-agent for this task.

Riset: mengapa task ARTEX selalu berakhir di sekitar 20 menit dan tidak pernah mencapai status `done`. Hanya baca + tulis satu file. Jangan jalankan docker, jangan buka .env, jangan ubah apa pun di /home/kelanach/cybersec/artex-lab.

Fakta terukur (pakai sebagai data, jangan diulang pengumpulannya):
- Task dengan `timeout_seconds=1200` berhenti tepat ~1200s. Task dengan `timeout_seconds=2400` berhenti di 1310s dan 1404s (bukan deadline) — log menunjukkan `run budget exhausted`.
- Task dengan budget 12M dan timeout 3000s berhenti ~3000s.
- Semua task berakhir `timeout`; hanya satu task (14) berakhir `done`, ketika goal-nya ditutup oleh evidence berjenis `fact` (7 edge `proves` dari fact). Task lain punya 0 edge `proves`.
- `finding_traffic_bindings` = 0 baris di seluruh database. `data/traffic/_index` hanya berisi 2 exchange (dari fingerprint panel), bukan traffic worker.
- `prove_goal` menolak menutup goal bila evidence-nya finding tanpa traffic binding terverifikasi.

Yang harus kamu cari dari sumber primer di /home/kelanach/cybersec/artex-lab/artex:
1. **Batas waktu ~20 menit**: cari konstanta/timeout default yang bernilai sekitar 20 menit (mis. `20*time.Minute`, `1200`, `RunSecs` default agent, HTTP client timeout runner, `ARTEX_WORKER_TIMEOUT`, `ARTEX_PLANNER_*`). Sebut file:baris untuk setiap kandidat dan jelaskan mana yang berlaku untuk worker, planner, dan pemanggilan `exec` runner.
2. **Settle sequence**: berapa lama drain, apa yang terjadi pada worker yang masih jalan, dan mengapa terminal state-nya `timeout` bukan `done` (`server/engine_timeout.go`, `server/engine_budget.go`).
3. **Syarat `done`**: rantai lengkap dari finding → `report_finding` → binding traffic → `prove_goal` → semua goal `met` → `GoalMet` → status `done`. Sebut file:baris tiap langkah, termasuk apa yang terjadi bila binding tidak ada.
4. **Kenapa traffic worker tidak terekam**: bandingkan jalur HTTP worker (proxy egress per-task) vs recording proxy panel; cari apakah ada opsi konfigurasi resmi untuk merantai keduanya. Sebut file:baris; kalau tidak ada, tulis tegas "tidak ada opsi konfigurasi di v0.7.1".
5. **Arti praktis**: apakah finding tanpa binding tetap valid dan bisa diekspor? Sebut handler export dan apa yang hilang (mis. tidak bisa menutup goal, tidak bisa retest otomatis).

Output: SATU file Markdown /home/kelanach/cybersec/research/artex-timeout-vs-done-2026-12-09.md. Struktur: ringkasan, tabel "gejala → sebab → file:baris", penjelasan rantai `done` dalam bahasa sederhana, lalu 3 opsi agar task mencapai `done` (dengan konsekuensi masing-masing). Maksimal 180 baris, bahasa Indonesia, jangan mengarang angka.

### 2026-12-09 15:04 · assistant

I'll start by exploring the repository structure to understand the codebase.

### 2026-12-09 15:04 · assistant

Version confirmed: v0.7.1. Now searching for the ~20 minute candidates.

### 2026-12-09 15:04 · assistant

Found a strong lead in CHANGELOG (default worker run 600→1200s). Tracing the constant.

### 2026-12-09 15:04 · assistant

Now tracing the `done` chain: `report_finding` → binding → `prove_goal` → `GoalMet`.

### 2026-12-09 15:05 · assistant

Now the traffic path: worker proxy vs recording proxy.

### 2026-12-09 15:10 · assistant

All evidence gathered. Writing the report.

### 2026-12-09 15:12 · assistant

Selesai. Output: `/home/kelanach/cybersec/research/artex-timeout-vs-done-2026-12-09.md` (160 baris, semua `file:baris` sudah diverifikasi satu per satu dengan `sed -n`).

Temuan inti (yang tidak terlihat dari data terukur):

1. **Ada dua jam 1200 s, bukan satu.** `agents.run_seconds` default 1200 (`db/db.go:289`, `server/server.go:453`) = jam per-*intent* worker, dan `tasks.timeout_seconds` = jam absolut task. Yang pertama **tidak** mengakhiri task — ia hanya menyetel intent `exhausted` dan membangunkan planner (`server/engine.go:1630-1635`). Jadi "20 menit" pada timeout 1200 kebetulan karena dua angka itu sama.

2. **Penyebab `timeout` bukan jam, tapi gerbang `prove_goal`.** Settle menulis `status := "timeout"` dan hanya `if met` mengubahnya (`server/engine_timeout.go:282-285`). `met` hanya datang dari planner, dan untuk finding ia menolak bila `VerifyFindingProofForNode` tidak menemukan binding (`agent/tools.go:1723`, `db/finding_traffic.go:583-587`). Pada `hardBudget`, round planner terakhir bahkan **dilewati** — `done` mustahil secara struktural.

3. **Traffic worker tidak mungkin terekam di sandbox — ini bukan salah konfigurasi.** `FilterPanelEnv` membuang `HTTP_PROXY`/`HTTPS_PROXY`/`ALL_PROXY`/`NO_PROXY` (`sandbox/validate.go:73-77`), container hanya memakai `artex-egress-<id>:3128` (`sandbox/docker.go:554-559`), dan proxy itu melakukan dial langsung tanpa upstream (`sandbox/proxy.go:67`). Recording proxy panel listen `127.0.0.1:8788` saja (`docker-compose.yml:88`). → **tidak ada opsi konfigurasi di v0.7.1** untuk merantai keduanya; `global_proxy` adalah upstream MITM, bukan rantai sebaliknya.

4. **Jalur `done` yang terbukti adalah `fact`, bukan finding** — dan itu persis task 14: provenance `recorded`/`operator` + `activity_id` valid melewati gerbang binding (`agent/tools.go:1650-1712`).

Tiga opsi di laporan: (1) tutup goal lewat `fact` tanpa ubah infra; (2) capture+binding nyala **dan** worker keluar dari sandbox; (3) binding manual dari sisi panel. Rekomendasi: Opsi 1 untuk lab, Opsi 2 hanya kalau finding HTTP harus benar-benar `done`.

Skill yang dipakai: tidak ada yang cocok dari daftar (ini investigasi baca-saja atas kode pihak ketiga, bukan implementasi); metodologi mengikuti aturan verifikasi `verification-before-completion`.


## Links

- Back to [[artex-lab Index]]
