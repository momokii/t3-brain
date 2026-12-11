---
type: "thread"
thread_id: "mcp:d89a5f40-a745-4383-a3a2-854f93e6b0c1"
project: "monid-tiktok-research"
status: "running"
settled: false
provider: "pi"
created: "2026-12-11T06:39:14.122Z"
updated: "2026-12-11T07:45:45.677Z"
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

### 2026-12-11 07:02 · assistant

**Docs & status.** README, handoff/spec status, dan task plan.

### 2026-12-11 07:03 · assistant

**Final verification** — fresh commands, full output.

### 2026-12-11 07:06 · assistant

**Status:** V0 `monid-research` selesai diimplementasikan, fixture-only, tanpa live call/API key/paid endpoint/commit.

## File

**Kode**
- `src/monid_research/client.py` — `POST /v1/run`, Bearer, `maxCost=0`, `Idempotency-Key`, allowlist 6 endpoint `sft`, 200/202/429/402/408/BLOCKED/provider non-2xx/malformed JSON, redaksi key.
- `src/monid_research/rate_limit.py` — 50/jam, 200/hari, 300/hari `sft`, ledger persisten, clock injection, reset 00:00 UTC.
- `src/monid_research/models.py` — model Pydantic + parser toleran untuk video/profile/comment/transcript/run.
- `src/monid_research/report.py` — Markdown + JSON deterministik, outlier ratio vs median kreator (min. 3 video), coverage disclaimer, escaping teks TikTok.
- `src/monid_research/cli.py` — `search/profile/videos/video/comments/transcript/brief`, `--out`, `--json`, `--no-comments`, `--no-transcript`.
- `pyproject.toml`, `.python-version` (3.12), `.gitignore`, `uv.lock`.

**Test/fixture**
- `tests/test_client.py`, `test_rate_limit.py`, `test_models.py`, `test_report.py`, `test_cli.py`, `tests/fixtures/*` (12 fixture).
- Semua HTTP di test memakai `respx`; tidak ada network.

**Docs**
- `README.md` — usage, limit, safety, error handling, known limitations.
- `HANDOFF.md`, `spec/SPEC-v0.md` — status di-update, success criteria ditandai.
- `tasks/plan.md`, `tasks/todo.md`, `tasks/README.md`.

## Verifikasi (fresh run)

```text
$ uv sync
Resolved 26 packages in 1ms
Audited 25 packages in 0.52ms

$ uv run ruff check .
All checks passed!

$ uv run ruff format --check .
25 files already formatted

$ uv run pytest -q
........................................................................ [ 75%]
........................                                                 [100%]

$ uv run pytest
96 passed in 1.14s
```

Tambahan:
- `uv run monid-research --help` → 7 command terdaftar.
- Tanpa `MONID_API_KEY` → exit 1, pesan jelas, tidak ada request.
- `brief` tanpa `--query/--handle` → exit 2 sebelum network.
- Secret scan `monid_live_[A-Za-z0-9]{20,}` → tidak ada key nyata.
- `git status` → bukan git repository; **tidak ada commit/push**.

## Known limitations

1. **Schema `sft` belum diverifikasi live.** Client mengirim field minimal sesuai spec (`query/limit/postedWithin/sortBy`, `handle`, `id`). `POST /v1/inspect` tetap sumber kebenaran sebelum smoke test.
2. **Belum ada live smoke test** — tidak ada key dan tidak ada persetujuan call gratis.
3. Free tier: maks 20 hasil search, 10 video/akun, 20 komentar top-level; tanpa replies/pagination.
4. Comment themes/content ideas = heuristik leksikal, bukan LLM; report English.
5. Ledger rate limit bersifat lokal per proses; bukan lock multi-proses dan tidak menghitung call dari tool lain.
6. `Idempotency-Key` di-bucket per UTC day; request identik di hari yang sama memakai run yang sama.
7. Belum ada cache, `~/brain` integration, atau paid endpoint.
8. TDD: red-green dijalankan untuk `rate_limit` dan `client`; `report`/`cli` test-first tanpa capture red phase terpisah.

**Langkah berikutnya (butuh keputusan):** beri `MONID_API_KEY` + persetujuan live free-tier, lalu jalankan `inspect` untuk 6 endpoint sebelum smoke test 5 call. Output `~/brain`, bahasa report Indonesia, cache, dan commit belum diubah tanpa izin.

Skills: `test-driven-development`, `incremental-implementation`, `verification-before-completion`; `implement` dijalankan manual sesuai aturan.

### 2026-12-11 07:32 · user

$research jadi aplikasi/saas ini tentang apa si, gunanya apa, ada freenya ga dan jika ada limitnya apa, jika manfaatkan free apa yang bisa didapatkan, free itu by api key atau gimana

### 2026-12-11 07:38 · assistant

Delegasi gagal (`fetch failed`, tanpa taskId). Saya kerjakan risetnya langsung dengan sumber primer; tidak ada retry ke model lain.

### 2026-12-11 07:44 · assistant

Sumber primer sudah terverifikasi (GET publik, tanpa auth/run). Saya tulis note risetnya.


## Links

- Back to [[monid-tiktok-research Index]]
