---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ac6f8f1f1-f7ff-4d9b-980f-aeaa2dcdc393%3Adelegate-task%3A277a992f-cf49-447f-9f17-5b050476f6d5"
project: "artex-lab"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-11T06:19:13.746Z"
updated: "2026-12-11T06:28:24.343Z"
source: "t3"
generated: true
---

# Riset gap konfigurasi ARTEX v0.7.1

- Project: [[artex-lab Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-11 06:19 · user

Act as the research sub-agent for this task.

Riset: knob konfigurasi ARTEX v0.7.1 yang **didokumentasikan tapi belum dipakai** oleh lab ini. Hanya baca + tulis satu file. Jangan jalankan docker, jangan buka .env, jangan ubah apa pun di /home/kelanach/cybersec/artex-lab.

Konteks lab (yang SUDAH diatur, jangan diusulkan lagi):
- `ARTEX_BIND_ADDR=127.0.0.1`, overlay tailnet opt-in (8790), 8788 loopback.
- `ARTEX_SANDBOX=required`, runner + worker + egress proxy per-task.
- `ARTEX_TASK_BUDGET_TOKENS=12000000`, `ARTEX_INTENT_BUDGET_TOKENS=400000`, `ARTEX_INTENT_BUDGET_TURNS=16`, `ARTEX_NOISE_PROFILE=quiet`.
- LLM: format openai, base URL opencode-go, model deepseek-v4.1-flash, `session_header_key=x-opencode-session`, context 1000K, max_tokens 32768, reasoning high; profil aktif (id 5).
- `agents.run_seconds=3600` untuk worker/planner/goals/mainagent/reporter/retester.
- Backup: user systemd timer harian + `scripts/backup.sh` (dump+keys+data+.env, SHA256SUMS, pg_restore -l), retensi 7.
- `scripts/reap.sh` + auto-reap di `artex-run.sh`.
- Log container dibatasi (json-file 10-20m x3).
- `egress-guard` OFF; `notify/channels` kosong; tidak ada metrik.

Yang harus kamu cari (sumber primer di /home/kelanach/cybersec/artex-lab/artex):
1. **Environment variables** di `.env.example` dan `README.md` yang TIDAK diatur di lab ini dan punya dampak nyata (bukan kosmetik). Kelompokkan: keamanan, biaya, operasional, observability. Untuk tiap variabel: nama, default, akibat bila dibiarkan kosong, file:baris.
2. **Settings yang disimpan di DB** (bukan env), mis. `agent_traffic_binding`, `traffic_capture`, prompt kustom per agent, tool bindings, kategori/template task, archive/retention. Cari di `db/config.go`, `server/server.go` (`/api/settings`), `db/schema.sql`. Sebutkan mana yang masih default.
3. **Fitur v0.7.1 yang butuh konfigurasi eksplisit dan belum dipakai**: task archive/storage, retester otomatis, coverage ledger, model pool/failover (`pool_exclude`, priority), rate limit per profil (`RatePerSecond`/`RatePerMinute`), `MaxTokensField`, `trusted_proxies`, `ARTEX_SECRET_KEY`, `ARTEX_DNS_RESOLVERS`, `ARTEX_TARGET_USER_AGENT`, `ARTEX_UNTRUSTED_BOUNDARY`, `ARTEX_LLM_PROXY`.
4. Untuk masing-masing: apakah **relevan** untuk lab single-host dengan 2 target produksi + 1 lab target, atau tidak relevan (jelaskan alasannya). Beri tanda **layak** / **tidak perlu**.
5. Terakhir: dari `docs/OPS.md` dan `docs/SANDBOX.md`, adakah prosedur operasional yang belum kita miliki (mis. rotasi kunci, upgrade pin, pemulihan bencana, audit log review)?

Output: SATU file `/home/kelanach/cybersec/research/artex-gap-analysis-2026-12-11.md`. Struktur: ringkasan (maks 5 baris), tabel gap `[variabel/fitur | default | dampak | relevan? | file:baris]`, lalu 3 bagian: wajib-segera, layak-nanti, tidak-perlu (dengan alasan). Maksimal 170 baris, bahasa Indonesia, jangan mengarang; kalau tidak ada di sumber tulis "tidak disebutkan".

### 2026-12-11 06:19 · assistant

I'll start by exploring the ARTEX source tree structure.

### 2026-12-11 06:26 · assistant

Sumber sudah lengkap. Menulis satu file output.

### 2026-12-11 06:28 · assistant

Selesai. Satu file ditulis: `/home/kelanach/cybersec/research/artex-gap-analysis-2026-12-11.md` (99 baris, ≤170).

**Isi ringkas**
- **Wajib-segera (4):** prosedur rotasi `jwt.key`/`secret.key` via `scripts/rotate-secrets.sh` (docs/OPS.md:100-124, belum ada di lab); `ARTEX_DNS_RESOLVERS` (enrichment resolve nama target *ungated* di luar proxy — `enrich/enrich.go:259`); kadens review `egress.jsonl`/`activity`/`server_logs`; harga profil (`price_*_per_m` = 0 → `cost_eur` tak dihitung).
- **Layak nanti:** `ARTEX_TASK_BUDGET_TURNS` (satu-satunya budget yang belum diisi), `ARTEX_TARGET_USER_AGENT`/`task_user_agents`, `ARTEX_LLM_PROXY`, rate limit profil, archive lokal, pemakaian retester, `llm_record`, triage dedup, `task_concurrency`, web search, shared browser, kategori/template, rollback upgrade + restore drill.
- **Tidak perlu (dengan alasan):** `ARTEX_SECRET_KEY` (keys/ persisten + dibackup), `trusted_proxies` (tanpa reverse proxy), `ARTEX_UNTRUSTED_BOUNDARY` (aktif default), LLM pool/`priority`/`pool_exclude` (1 profil → `len(members) < 2` = no-op), `max_tokens_field` (DeepSeek pakai `max_tokens`), S3, `agent_traffic_binding` (worker sandbox tak lewat recording proxy 8788), `coverage_ledger`, retry policy, prompt kustom, update check, gh idra, image tag.

Temuan sampingan yang tidak ada di brief: `ARTEX_RUNNER_TOKEN` **tidak punya prosedur rotasi** di OPS/SANDBOX (hanya disebut digenerate `install.sh`/`update.sh`).

Batasan yang saya patuhi: hanya baca; `.env` tidak dibuka dan tidak ada query DB — status "belum dipakai" mengikuti brief, dan itu dinyatakan eksplisit di file. Tanpa skill (tugas riset baca-saja, tidak ada skill yang dimuat).


## Links

- Back to [[artex-lab Index]]
