---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A18bb9344-6c8c-45b6-8878-263e93bdadfa%3Adelegate-task%3Abb24ed35-3aae-410c-8b60-02e6ea4468f0"
project: "artex-lab"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-06T02:26:52.527Z"
updated: "2026-12-06T02:30:06.276Z"
source: "t3"
generated: true
---

# Riset checklist kesiapan operasional ARTEX

- Project: [[artex-lab Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-06 02:26 · user

Act as the research sub-agent for this task.

Riset: checklist kesiapan operasional ("readiness gate") untuk menjalankan ARTEX v0.7.1 sebagai lab pentest yang sah. Hanya baca + tulis satu file; jangan jalankan docker, jangan buka .env, jangan pakai API key.

Sumber primer yang WAJIB dibaca (ada di disk):
- /home/kelanach/cybersec/artex-lab/artex/docs/OPS.md
- /home/kelanach/cybersec/artex-lab/artex/docs/SANDBOX.md
- /home/kelanach/cybersec/artex-lab/artex/docs/local-systemd-deployment.md
- /home/kelanach/cybersec/artex-lab/artex/README.md (bagian deployment, LLM, budget, scope, reverse proxy)
- /home/kelanach/cybersec/artex-lab/artex/SECURITY.md
- /home/kelanach/cybersec/artex-lab/artex/docker-compose.yml dan docker-compose.egress.yml
- /home/kelanach/cybersec/research/artex-2026-12-03.md dan artex-vs-strix-2026-12-03.md (konteks risiko)

Yang harus dihasilkan: SATU file Markdown di /home/kelanach/cybersec/research/artex-readiness-checklist-2026-12-06.md berisi checklist yang bisa dieksekusi orang lain, dikelompokkan:

1. **Identitas & supply chain** — pin versi, verifikasi artefak, apa yang harus dicek saat update (sebut file/URL sumber).
2. **Isolasi & batas jaringan** — apa yang docs sendiri anggap wajib (sandbox required, egress policy, reverse proxy, bind address), plus kontrol mana yang TIDAK dicakup (IPv6, container→host/gateway).
3. **Otorisasi & scope** — bagaimana operator harus meng-approve scope, apa arti `approved_by_operator`, apa akibatnya bila hanya agent yang menambah scope.
4. **Biaya & kuota** — variabel budget apa saja (TASK_*, INTENT_*), batas praktis yang disebut docs, dan cara memantau pemakaian.
5. **Data & pemulihan** — apa yang perlu di-backup menurut docs, retensi, apa yang hilang bila volume hilang.
6. **Observability** — apa yang tersedia (activity, findings, export, webhook per-event) dan apa yang TIDAK ada (metrics/Prometheus), beserta konsekuensinya.
7. **Legal/otorisasi** — ringkas apa yang Microsoft dan SECURITY.md tekankan, satu paragraf.

Untuk tiap butir: tandai **wajib** atau **disarankan**, dan beri rujukan `file:baris` atau URL. Kalau sebuah butir tidak disebut di sumber mana pun, tulis "tidak disebutkan di sumber — ini rekomendasi saya" dan tandai jelas sebagai rekomendasi, bukan kutipan.

Akhiri dengan tabel "gap yang paling sering dilewatkan" (maksimal 6 baris) yang khusus menyorot: sandbox off, egress-guard off, scope agent-approved, budget tak dibatasi, keys tak di-backup, tidak ada metrik.

Bahasa Indonesia, maksimal 200 baris. Jangan mengarang angka.

### 2026-12-06 02:26 · assistant

I'll start by reading the primary sources on disk.

### 2026-12-06 02:30 · assistant

File tulis: `/home/kelanach/cybersec/research/artex-readiness-checklist-2026-12-06.md` — 199 baris, 7 seksi, 35 butir **wajib**, 12 **disarankan**, 7 butir bertanda `[rekomendasi]` eksplisit, ditutup tabel 6 gap.

Temuan yang paling menentukan gate:

- **Batas isolasi punya dua lapis yang sering dikira satu.** Proxy egress per-task (SANDBOX.md:21-27) memblokir metadata cloud + IPv6; `egress-guard` level host (opt-in, `docker-compose.egress.yml:5`) **IPv4-only** (egress-guard/README.md:47) dan trafik container→gateway **bypass** karena lewat `INPUT`, bukan `DOCKER-USER` (README.md:52). Sandbox `required` tidak menutup dua gap ini.
- **`approved_by_operator` bukan label dokumentasi**, ia yang memberi egress; `add_task_scope` selalu `false` (SANDBOX.md:77,86). Target-gate ≠ scope (SANDBOX.md:93) — ini jebakan operasional paling umum.
- **Budget default = tanpa batas** (`README.md:694`), dan floor praktis 50.000 token adalah angka docs, bukan estimasi (`README.md:704`). Chat/side questions tidak dihitung ke cap (`README.md:711-712`).
- **Key wajib di-backup terpisah dari dump DB**; dump tanpa `secret.key` tidak bisa memulihkan secret (`README.md:908-913`, `OPS.md:63`).
- **Tidak ada metrik/Prometheus** — saya verifikasi dengan grep: tak ada `prometheus`/`otel` di `go.mod` maupun source Go. Satu-satunya sinyal mesin `/api/health`; konsekuensinya ditandai sebagai observasi + rekomendasi, bukan kutipan.

Sumber primer dibaca: `OPS.md`, `SANDBOX.md`, `local-systemd-deployment.md`, `README.md` (config/LLM/budget/reverse-proxy/update/legal), `SECURITY.md`, `docker-compose.yml`, `docker-compose.egress.yml`, plus `egress-guard/README.md`, `notify/notify.go`, `.github/workflows/release.yml`, dan dua catatan riset. Docker tidak dijalankan, `.env` tidak dibuka, tidak ada API key.


## Links

- Back to [[artex-lab Index]]
