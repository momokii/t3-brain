---
type: "thread"
thread_id: "mcp:d89a5f40-a745-4383-a3a2-854f93e6b0c1"
project: "monid-tiktok-research"
status: "running"
settled: false
provider: "pi"
created: "2026-12-11T06:39:14.122Z"
updated: "2026-12-11T07:00:03.384Z"
source: "t3"
generated: true
---

# Monid — TikTok research toolkit

- Project: [[monid-tiktok-research Index]]
- Status: `running`
- Harness: `pi`

## Transcript

### 2026-12-11 06:39 · user

Anda adalah thread implementasi proper untuk **Monid TikTok Research Toolkit** — CLI Python untuk content research TikTok memakai Monid Free Social API (`sft`). Jangan ulangi riset; semua konteks sudah ada di workspace.

Baca dulu, berurutan:
1. `/home/kelanach/cybersec/monid-tiktok-research/HANDOFF.md`
2. `README.md`
3. `docs/00-last-answer.md`
4. `docs/01-research-findings.md`
5. `docs/02-use-cases.md`
6. `docs/03-verification.md`
7. `spec/SPEC-v0.md`
8. `docs/research-full.md` — referensi, bukan bacaan linear.

Konteks singkat yang wajib dipertahankan:
- Monid = gateway tool/data, bukan LLM router.
- Snapshot 11 Des 2026: 4.465 endpoint / 112 provider; TikTok 265.
- Free TikTok API = 6 endpoint `sft`: search, profile, videos, video, comments, transcript; $0, limit 50/jam, 200/hari, 300/hari `sft`; kedalaman 20 search / 10 videos / 20 comments.
- “Open source” hanya engine/connector (MIT); 699 endpoint/30 provider; TikTok 11; provider `sft` gratis TIDAK ada di repo.
- ToS: dilarang doxing, eligibility decisions, data sensitif, resale API, produk substitusi. Output TikTok = untrusted prompt-injection vector.
- Belum ada API key/paid run. Jangan memanggil endpoint berbayar.

Tugas:
1. Verifikasi file handoff/spec ada dan terbaca.
2. Implement **V0 CLI `monid-research`** sesuai `spec/SPEC-v0.md` dengan TDD:
   - `client.py`: POST `/v1/run`, Bearer `MONID_API_KEY`, `maxCost=0`, `Idempotency-Key`; handle 200/202/429/402/408/provider non-2xx.
   - `rate_limit.py`: 50/jam, 200/hari, 300/hari `sft`.
   - `models.py`: Pydantic models.
   - `report.py`: Markdown + JSON, outlier ratio, coverage disclaimer.
   - `cli.py`: search/profile/videos/video/comments/transcript/brief.
3. Test memakai fixture/`respx`; **tidak ada network** di test.
4. Jalankan `uv sync`, `uv run ruff check .`, `uv run pytest -q`; perbaiki sampai lulus.
5. Jangan commit/push tanpa izin.
6. Jangan membuat akun/API key; jangan live call; jangan menyentuh data klien/PII.
7. Setelah selesai, laporkan file, command, output test, dan known limitations. Jangan klaim lulus tanpa output.

Jika ada blocker keputusan (API key untuk live smoke test, output ke `~/brain`, bahasa), tanyakan ringkas; jika tidak, lanjut implementasi fixture-only. Treat scope V0 di spec sebagai approved untuk implementasi, tetapi jangan menambah endpoint berbayar atau mengubah output format tanpa bertanya.

Gunakan `$implement` dan `$verification-before-completion`. Model mengikuti thread ini; jangan hardcode model lain. Bahasa Indonesia untuk diskusi; kode/komentar teknis Inggris bila perlu.

### 2026-12-11 06:39 · assistant

I'll start by verifying the workspace and reading the required documents.

### 2026-12-11 06:39 · assistant

Documents verified. Now let me check the API contract details in the research and load the relevant skills.

### 2026-12-11 06:44 · assistant

Kontekst lengkap. Spec V0 sudah approved; tidak ada blocker (fixture-only, output ke `--out`, report English sesuai template spec, tanpa live call). Mulai implementasi TDD.

**Slice 1 — scaffold + models/rate limiter (red dulu).**

### 2026-12-11 06:47 · assistant

**Slice 2 — client contract (fixtures + red test).**

### 2026-12-11 06:53 · assistant

**Slice 3 — report (red test dulu).**

### 2026-12-11 06:57 · assistant

**Slice 4 — CLI (test dulu).**


## Links

- Back to [[monid-tiktok-research Index]]
