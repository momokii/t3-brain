---
type: "thread"
thread_id: "mcp:d89a5f40-a745-4383-a3a2-854f93e6b0c1"
project: "monid-tiktok-research"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-11T06:39:14.122Z"
updated: "2026-12-11T10:31:33.648Z"
source: "t3"
generated: true
---

# Monid — TikTok research toolkit

- Project: [[monid-tiktok-research Index]]
- Status: `completed`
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

### 2026-12-11 07:48 · assistant

**Jawaban singkat:** **Monid** adalah SaaS gateway data/tool untuk agent — satu key, satu saldo, lalu `discover → inspect → run` endpoint dan bayar per call. Ini **bukan** LLM router dan **bukan** official TikTok API. Toolkit `monid-research` yang kita buat adalah **CLI lokal** yang memakai free tier Monid, bukan SaaS.

## Apa dan gunanya

- Katalog live: **4.465 endpoint / 112 provider**; TikTok **265 endpoint**; provider `sft` **22 endpoint gratis**, 6 di antaranya TikTok.
- Gunanya: satu integrasi untuk search/scrape/social data/enrichment, dengan harga dan health per endpoint. Untuk proyek ini: search video, profil, video terbaru, detail video, komentar, transcript, lalu bikin brief/outlier.
- Batasnya: TikTok hanya **read-only** — tidak bisa posting, login, komentar, atau DM. Untuk analisis dalam tetap perlu endpoint berbayar.

## Free tier-nya ada

Ya. Enam endpoint TikTok `sft` berharga **$0,00/call**, dan tag resmi `free` menyebutnya **permanent free tier** — bukan trial kredit. Total ada **22 endpoint `sft` gratis**, bukan cuma TikTok.

| Limit | Nilai | Cakupan |
|---|---:|---|
| Per jam | **50 call** | Free social: IG, YouTube, TikTok, X, Reddit, LinkedIn |
| Per hari | **200 call** | Free social yang sama; **per workspace** |
| Per hari `sft` | **300 call** | Semua endpoint `sft`, termasuk web search/baca halaman/cari orang |
| Reset harian | **00:00 UTC** | Jendela harian |
| Hasil kosong | **Tidak dihitung** | “Empty results that cost us nothing don't count” |
| Kelebihan | `RATE_LIMITED` | Server memberi detik untuk menunggu |

Kalau **hanya** memakai TikTok, batas yang mengikat adalah **200/hari** (lebih kecil dari 300/hari `sft`) plus **50/jam**. Di atas limit, Monid punya endpoint berbayar; tidak ada dokumentasi auto-failover.

## Yang didapat dari free

| Endpoint | Free |
|---|---|
| `search` | maks **20 video**; field id/url/author/text/likes/comments/shares/views/duration/postedAt/thumbnail; window rolling 24 jam–180 hari; sort relevance/most-liked/date |
| `profile` | handle, bio, followers, following, posts, likes, verified, private, avatar |
| `videos` | maks **10 post terbaru** per akun |
| `video` | detail satu video + hashtags; **tanpa download link** |
| `comments` | maks **20 komentar top-level**, satu halaman; replies hanya dihitung, teksnya tidak |
| `transcript` | full text + timed segments (`startMs`, `durationMs`); language null |

**Tidak gratis:** daftar followers/following, replies komentar, sounds, trending, ads library, download link, dan pagination dalam.

## Free itu by API key atau gimana?

**Bukan per API key.** Yang gratis adalah endpoint-nya; kuota melekat pada **workspace**. Key hanyalah kredensial masuk ke workspace itu.

- REST/CLI/kode: **Monid API key** (`Authorization: Bearer ...`) atau OAuth/JWT.
- MCP: **OAuth** — connect ke `https://mcp.monid.ai/v1`, login, pilih workspace.
- **Tidak perlu API key/akun developer TikTok.** “No API key” di marketing maksudnya tanpa key TikTok, bukan tanpa key Monid.
- Buat key di `https://app.monid.ai/access/api-keys`; key hanya ditampilkan sekali.
- Selalu kirim **`maxCost: 0`** — schema run menyatakan “0 allows only free runs”.
- Key baru di workspace yang sama **tidak menambah kuota** (implikasi dari “per workspace” + “key bound to workspace”). Jangan buat key/workspace baru untuk bypass limit; ToS melarang circumvent rate limit.

**$1 free credit** untuk akun baru adalah kredit one-time untuk endpoint **berbayar**. Itu bukan free tier dan bukan syarat untuk enam endpoint gratis. Apakah kartu/wallet aktif diperlukan untuk call $0 tidak dijelaskan di sumber.

## Catatan penting

- Dokumentasi input `sft` **tidak konsisten**: halaman free memakai `input` flat (`query/limit/postedWithin/sortBy`), sedangkan reference `POST /v1/run` memakai composite `{body, queryParams, pathParams}`. Jalankan `POST /v1/inspect` (gratis) sebelum live call.
- Belum ada uji live: tidak ada API key, tidak ada `POST /v1/run`, tidak ada paid call. Angka 50/200/300 

… (dipotong, 4559 karakter)

### 2026-12-11 07:53 · user

Delegated task node:delegated-task:command%3Amcp%3Ad675e5a5-8413-4881-8c35-55ed3d5144d6%3Adelegate-task%3Accdbce7a-25b7-4373-94b1-2ee2dbe70bca (Monid SaaS & free tier FAQ) [completed]:
**File baru:** `/home/kelanach/cybersec/monid-tiktok-research/docs/04-saas-free-tier-faq.md`
**Index:** `docs/README.md` sudah ditambah baris `04-saas-free-tier-faq.md`. Tidak ada perubahan code, tests, HANDOFF, spec, atau README root.

**Ringkasan**
1. Monid = gateway data/tool untuk agent (`discover → inspect → run`), satu kredensial + satu saldo; **bukan** LLM router dan **bukan** official TikTok API.
2. Free tier ada: **6 endpoint TikTok $0/call**, tag `free` dinyatakan **permanent**; total **22 endpoint `sft`** juga $0.
3. Limit: **50/jam**, **200/hari** bucket social, **300/hari** semua `sft`, **per workspace**, reset **00:00 UTC**.
4. Hasil kosong/404: vendor mengecualikan “empty results that cost us nothing”, tetapi apakah 404 termasuk counter **tidak eksplisit**; 50/jam rolling vs jam kalender juga tidak eksplisit.
5. Free **bukan per API key**: kuota menempel workspace; banyak key di workspace yang sama tidak menambah kuota; MCP OAuth juga workspace-bound.
6. Tetap butuh **akun Monid + API key atau OAuth**; **bukan** API key TikTok. “No API key” marketing = tanpa key/akun developer TikTok.
7. **$1 free credit** terpisah: one-time, untuk call berbayar, satu per workspace (`MONID-SIGNUP`), bukan free tier.
8. Yang didapat: search maks 20, profile (termasuk **angka** followers/following), videos maks 10, detail video, comments maks 20 top-level, transcript + timestamp.
9. Tidak gratis: **daftar** follower/following, isi replies, sounds, trending, ads, download, dan pagination dalam.
10. Praktis: `MONID_API_KEY`, `maxCost=0`, allowlist 6 endpoint, guard lokal 50/200/300; schema input flat vs composite belum terverifikasi.
11. Risiko: ToS (resale/substitute, doxing, eligibility, sensitive data), prompt injection dari caption/komentar/transcript, privasi/provider, liability cap, dan angka katalog yang berubah.
12. **Tidak ada API key, akun, live run, atau paid call** dalam riset ini.

**Sumber gagal:** `https://monid.ai/pricing` → **404** (tidak dipakai; harga diambil dari `docs/guide/pricing.md`). Semua **32 URL primer** yang dikutip di note mengembalikan **200**.

**Belum terverifikasi:** enforcement rate limit live; apakah 404 masuk counter; reset 300/hari; agregasi multi-key; apakah $1 otomatis/expiry; schema `POST /v1/inspect` dan bentuk JSON persis; kualitas transcript; MCP tool schema; retensi di provider; legalitas scraping per yurisdiksi.

Skill: tidak ada skill khusus yang dimuat; verifikasi dilakukan langsung ke sumber primer.

### 2026-12-11 07:58 · assistant

Delegated research selesai. Ringkasannya:

## Monid itu apa

**Monid = SaaS gateway data/tool untuk agent**, bukan LLM router dan bukan official TikTok API. Alurnya `discover → inspect → run`: satu kredensial, satu saldo, bayar per call. Katalog live: **4.465 endpoint / 112 provider**; TikTok **265 endpoint**. Untuk TikTok, Monid hanya **read-only** — tidak bisa posting, login, komentar, atau DM.

`monid-research` di repo ini adalah **CLI lokal**, bukan SaaS. Ia memakai free tier Monid lewat `MONID_API_KEY`, hanya 6 endpoint TikTok `sft`, `maxCost=0`, dan guard rate limit lokal.

## Free tier-nya ada

Ya — **6 endpoint TikTok $0,00/call**, tag `free` dinyatakan **permanent** oleh vendor. Total ada **22 endpoint `sft` gratis**; listing publik saat ini semuanya social (TikTok, YouTube, Reddit, Instagram, LinkedIn). Provider description juga menyebut web search/page reading/people search, tetapi belum terlihat di listing — jangan asumsikan gratis sampai terlihat di registry.

| Limit | Nilai | Cakupan |
|---|---:|---|
| Per jam | **50 call** | Free social: IG, YouTube, TikTok, X, Reddit, LinkedIn |
| Per hari | **200 call** | Free social yang sama; **per workspace** |
| Per hari `sft` | **300 call** | Semua endpoint `sft` |
| Reset harian | **00:00 UTC** | Eksplisit untuk kuota harian social; reset 300 tidak disebut terpisah |
| Hasil kosong | **Tidak dihitung** | “Empty results that cost us nothing don't count” |
| Kelebihan | `RATE_LIMITED` | Server memberi detik untuk menunggu |

Kalau hanya memakai TikTok, yang mengikat adalah **200/hari** plus **50/jam**. Di atas limit tersedia endpoint berbayar, tetapi **tidak ada auto-failover/auto-upgrade** yang terdokumentasi. Apakah 404 private/deleted masuk counter **tidak eksplisit**; jangan loop 404 untuk “menghemat” kuota.

## Yang didapat dari free

| Endpoint | Free |
|---|---|
| `search` | maks **20 video**; window rolling 24 jam–180 hari; sort relevance/most-liked/date-posted |
| `profile` | **angka** followers, following, posts, likes, bio, verified, private |
| `videos` | maks **10 post terbaru** per akun |
| `video` | detail satu video + hashtags; **tanpa download link** |
| `comments` | maks **20 komentar top-level**, satu halaman; replies hanya jumlahnya |
| `transcript` | full text + timed segments (`startMs`, `durationMs`); language null |

**Koreksi penting:** **angka** followers/following gratis lewat `profile`; yang **tidak gratis** adalah **daftar** follower/following, isi replies, sounds, trending, ads, download, dan pagination dalam.

## Free itu by API key atau gimana?

**Bukan per API key.** Free tier adalah properti **endpoint + workspace**. Key hanyalah kredensial masuk ke workspace; kuota melekat pada workspace.

- REST/CLI/kode: **Monid API key** (`Authorization: Bearer ...`) atau OAuth/JWT.
- MCP: **OAuth** — connect ke `https://mcp.monid.ai/v1`, login, pilih workspace.
- **Tidak perlu API key/akun developer TikTok.** “No API key” di marketing maksudnya tanpa key TikTok.
- Buat key di `https://app.monid.ai/access/api-keys`; key hanya ditampilkan sekali.
- Selalu kirim **`maxCost: 0`** — “0 allows only free runs”.
- Banyak key di workspace yang sama **tidak menambah kuota**. Jangan buat banyak workspace/akun untuk bypass; ToS melarang circumvent rate limit.

**$1 free credit** untuk akun baru adalah credit pendaftaran **`MONID-SIGNUP`**, satu per workspace, untuk call **berbayar** — bukan free tier dan bukan syarat untuk 6 endpoint gratis. Promotional credit tidak di-refund.

## Catatan sebelum live

- Dokumentasi input `sft` **tidak konsisten**: halaman free memakai `input` flat, reference `POST /v1/run` memakai composite `{body, queryParams, pathParams}`. Jalankan `POST /v1/inspect` dulu.
- Vendor menulis `sortBy: date-posted`; toolkit kita masih memakai `date` — perlu disamakan sebelum live.
- Belum ada uji live: tidak ada key, akun, `POST /v1/run`, atau paid call.
- ToS: dilarang resale/substitute API, bypass limit, keputusan eligibility, data sensitif, da

… (dipotong, 4304 karakter)

### 2026-12-11 09:47 · user

jadi untuk akses rate limit didasarkan ip? tak perlu login?

### 2026-12-11 09:48 · assistant

**Bukan IP.** Limit free tier dihitung **per workspace**, bukan per IP:

- Registry: `"50/hour, 200/day ... 300/day ... **Per workspace**."`
- Halaman free: `"A workspace gets 50 free calls an hour and 200 a day..."`

Jadi ganti IP/VPN tidak menambah kuota. Itu juga termasuk bypass dan dilarang ToS §3.3(c).

## Perlu login/akun?

**Perlu akun Monid**, tapi **tidak perlu login TikTok**.

| Jalur | Kredensial |
|---|---|
| REST / CLI / kode | **Monid API key** (`Authorization: Bearer ...`) |
| MCP | **OAuth** — login Monid, pilih workspace |
| TikTok | **Tidak perlu** API key/akun developer TikTok |

Semua `/v1/*` wajib Bearer auth. Tanpa key/OAuth, enam endpoint TikTok gratis **tidak bisa dipanggil**.

Nuansanya:

- Kalau **sudah punya key**, call tidak perlu login interaktif — key itu sendiri adalah autentikasinya.
- Tapi key hanya bisa dibuat dari **akun Monid** di `app.monid.ai/access/api-keys`, dan key terikat ke **workspace** pemiliknya.
- MCP memakai **OAuth login**, bukan key manual.
- Yang bisa diakses **tanpa auth** hanya public registry seperti `/public/v1/stats`, `/categories`, dan detail endpoint — itu metadata katalog, **bukan data TikTok**.
- Beberapa key di workspace yang sama **tetap berbagi satu kuota**. Banyak workspace/akun untuk menambah kuota = circumvention, dilarang ToS.
- **x402/USDC** bisa dipakai tanpa akun untuk call berbayar, tetapi keenam endpoint `sft` gratis punya `supportedX402Networks: []` — jadi bukan jalan “tanpa login” untuk free tier.

IP memang dikumpulkan Monid untuk security/fraud/analytics, tetapi **bukan dasar perhitungan rate limit**. Dasar kuotanya tetap **workspace**.

### 2026-12-11 09:48 · user

jadi butuh akun buat baru ya?

### 2026-12-11 09:49 · assistant

Ya — **butuh akun Monid**, bukan akun TikTok.

- **Pertama kali:** sign up di `app.monid.ai` → workspace → buat API key di `app.monid.ai/access/api-keys`, atau connect MCP lewat OAuth.
- **Sudah punya akun Monid:** tidak perlu bikin akun baru. Pakai workspace/key yang ada. Free tier menempel ke **workspace**, bukan ke “akun baru”.
- **Tanpa akun/key/OAuth:** enam endpoint TikTok tidak bisa dipanggil. Yang bisa dibaca tanpa auth hanya public registry (stats/categories/detail endpoint) — metadata, bukan data TikTok.
- **Tidak perlu** akun developer TikTok atau TikTok API key.
- Free tier-nya **$0**; halaman vendor menyebut kredit $1 “no card required”, tetapi saya belum menjalankan alur signup jadi tidak bisa memastikan form-nya tidak meminta kartu.
- Jangan bikin banyak akun/workspace untuk menambah kuota — itu bypass rate limit dan dilarang ToS.

Jadi: **belum punya akun → ya, buat satu. Sudah punya → langsung pakai workspace itu.** Satu workspace sudah cukup untuk kuota 50/jam, 200/hari social, dan 300/hari `sft`.

### 2026-12-11 09:52 · user

monid_live_0SzqzeKPnrGYdaExkDfLkZ0r

ini ya punya saya, test awal coba

### 2026-12-11 09:52 · assistant

Key-nya saya pakai hanya untuk satu tes awal: `whoami` → `inspect` (gratis) → satu call `profile` (`maxCost=0`). Tidak ada endpoint berbayar, dan key tidak saya tulis ke file.

### 2026-12-11 09:53 · assistant

Key valid; `inspect` + satu call `profile` berhasil (`COMPLETED`, provider 200). Saya cek bentuk output run-nya (tanpa menampilkan data sensitif), lalu tes CLI.

### 2026-12-11 09:53 · assistant

Live test menemukan satu bug parser: output `profile` asli itu **flat** (`followers`, `posts`, ...), bukan `user/stats`. Saya perbaiki `posts → video_count` dengan test dulu.

### 2026-12-11 09:54 · assistant

Profile live test via CLI berhasil: `COMPLETED`, provider 200, **cost $0**, data NASA terisi. Saya tes satu search kecil (limit 3) untuk memastikan endpoint utama dan parser video.

### 2026-12-11 09:54 · assistant

Live test lolos untuk `profile` dan `search`, cost $0. Saya catat hasilnya di README + note, dan tandai yang belum diuji.

### 2026-12-11 09:56 · assistant

`profile` + `search` sudah live dan cost $0. Saya lanjutkan smoke test 4 endpoint sisanya dengan video dari hasil search, supaya tahu mana yang sudah benar-benar jalan.

### 2026-12-11 09:57 · assistant

Live test menemukan bug kedua: `video`/`comments`/`transcript` memakai field **`video`**, bukan `id`. Saya ubah test dulu, lalu client, lalu ulangi call live.

### 2026-12-11 09:58 · assistant

Enam endpoint live sudah jalan. Satu discrepancy tersisa: vendor memakai `sortBy=date-posted`, CLI kita masih `date`. Saya perbaiki dengan test + alias, lalu tes live `date-posted`.

### 2026-12-11 10:01 · assistant

Semua 6 endpoint live lolos. Saya finalisasi dokumentasi + verifikasi ulang, lalu kasih hasil dan catatan rotasi key.

### 2026-12-11 10:02 · assistant

Key valid. Test awal lolos — semua **6 endpoint free TikTok** berhasil, `COMPLETED`, provider 200, **cost $0**. Tidak ada endpoint berbayar.

| Endpoint | Hasil live | Cost |
|---|---|---:|
| `profile nasa` | 2.600.000 followers, 23 following, 72 posts, 13.100.000 likes, verified | $0 |
| `search "space telescope"` | 3 video; top 3.103.014 views | $0 |
| `videos nasa` | 10 post terbaru | $0 |
| `video <id>` | detail video, durasi 73 detik | $0 |
| `comments <id>` | 20 komentar top-level; analysis jalan | $0 |
| `transcript <id>` | 25 segmen, 1.084 karakter, language null | $0 |
| `search --sort-by date-posted` | 2 video; sort diterima | $0 |

## Bug live yang ditemukan & diperbaiki

1. **`profile` output ternyata flat** (`posts`, `followers`, ...), bukan `user/stats`. `posts` sekarang dipetakan ke `video_count`.
2. **`video`/`comments`/`transcript` memakai field `video`**, bukan `id`. Client sudah diperbaiki dan diuji ulang live.
3. **`sortBy` vendor adalah `date-posted`**, bukan `date`. Sekarang `date` dinormalisasi ke `date-posted`.

Verifikasi ulang:

```text
uv run ruff check .          → All checks passed!
uv run ruff format --check . → 26 files already formatted
uv run pytest                → 99 passed in 1.22s
```

Output live ada di `/tmp/monid-live-test/` (Markdown + JSON), bukan di repo.

## Penting: rotasi key

Key yang kamu kirim sudah muncul di chat/log, jadi anggap terekspos. **Revoke/rotate sekarang** di `app.monid.ai/access/api-keys`, lalu set key baru lewat environment:

```bash
export MONID_API_KEY='key_baru'
```

Jangan paste key baru di chat. Key lama tidak tersimpan di repo, output, state file, atau bash history (sudah saya scan), tetapi tetap sebaiknya dirotasi. Tidak ada paid call, dan semua call memakai `maxCost=0`.

Docs/status sudah diperbarui (`README`, `docs/04`, `HANDOFF`, `spec`, `tasks`). Belum ada commit — workspace ini bukan git repository.

### 2026-12-11 10:18 · user

medsos free yang bagus dan bisa digunakan apa aja ya?

### 2026-12-11 10:19 · assistant

Di **Monid Free Social API (`sft`)** saat ini ada **22 endpoint gratis** di 5 platform:

| Platform | Endpoint gratis | Kedalaman | Paling cocok untuk |
|---|---|---|---|
| **TikTok** | 6: search, profile, videos, video, comments, transcript | Search **20**, videos **10**, comments **20**, transcript | Short-form content, hook, outlier, ide video |
| **YouTube** | 6: search, video, transcript, comments, channel, channel-videos | Search **10**, channel videos **10**, comments **20**, transcript + language | Long-form, transcript, riset channel |
| **Reddit** | 5: search, subreddit-posts, post, comments, user | Search **10**, subreddit posts **25**, comments **25** (threaded, ada `parentId`/`depth`), user karma | Pain point, opini, riset audiens/komunitas |
| **Instagram** | 4: profile, posts, reels, comments | Posts **12–36**, reels **12/halaman** (cursor), comments **50** | Riset visual, kompetitor, reels |
| **LinkedIn** | 1: search | **10 orang** per call; filter title/company/location/keywords | B2B/GTM/recruiting, discovery orang |

**X/Twitter** disebut di teks limit, tetapi **tidak muncul di 22 endpoint free saat ini**. Facebook/Threads juga tidak ada di listing free. Jadi jangan rencanakan workflow free untuk platform itu.

## Mana yang “bagus”?

Tergantung kebutuhan:

1. **Content research video** → **TikTok + YouTube**
   - TikTok paling luas untuk short-form: search 20, comments 20, transcript.
   - YouTube lebih kuat untuk long-form: transcript punya `language` + timed segments, channel videos 10.
2. **Riset audiens/pain point** → **Reddit**
   - Ini yang paling bagus untuk komentar: 25 komentar dalam thread order, termasuk replies, `parentId`, dan `depth`.
   - Subreddit posts 25 per call; search 10.
3. **Riset visual/kompetitor** → **Instagram**
   - Comments sampai **50** (paling dalam di antara free), posts sampai 36, reels bisa pagination via cursor.
   - Catatan: call posts bisa makan waktu ~1 menit.
4. **B2B/GTM** → **LinkedIn**
   - Search orang berdasarkan title/company/location/keywords, maks 10 orang.
   - **Tidak ada email/telepon**; hanya nama, headline, title, company, location, URL.

## Batas yang berlaku ke semua

Semua platform di atas **berbagi kuota yang sama**:

- **50 call/jam**
- **200 call/hari** untuk free social
- **300 call/hari** untuk semua endpoint `sft`
- **per workspace**, reset **00:00 UTC**

Jadi TikTok + YouTube + Reddit + Instagram + LinkedIn **tidak** punya kuota terpisah. Memakai banyak platform mengurangi jatah yang sama.

Yang tetap **tidak gratis**: daftar followers/following, sounds, trending, ads, download, dan pagination dalam. **Angka** followers/following tetap gratis lewat profile/channel/user; yang berbayar adalah **daftarnya**.

## Pilihan praktis

- **Kalau hanya boleh pilih satu:** **TikTok** untuk content research; **Reddit** untuk riset audiens/pain point.
- **Workflow murah:** search dulu, lalu panggil detail/transcript/comments hanya untuk hit yang penting. Search YouTube/Reddit kadang mengembalikan field null; detail endpoint melengkapinya.
- **Kombinasi bagus:** TikTok (trend/hook) + YouTube (transcript mendalam) + Reddit (pain point) + Instagram (visual) + LinkedIn (orang), tetapi ingat 200/hari itu dibagi bersama.
- Semua tetap butuh **Monid key/OAuth**; tidak perlu login/API key TikTok/YouTube/Reddit/Instagram/LinkedIn.

Detail sumber dan catatan lengkap ada di `docs/04-saas-free-tier-faq.md`.

### 2026-12-11 10:25 · user

$research  didasarkan data yang ada coba cari ide untuk sebuah aplikasi dikembangkan didasarkan pada saas ini, didasarkan pada memaksimalkan free tier yang ada

### 2026-12-11 10:27 · assistant

Saya sintesis ide produknya langsung dari data free tier yang sudah terverifikasi (tanpa live call baru), lalu simpan sebagai note riset baru.

### 2026-12-11 10:31 · assistant

Ide yang paling masuk akal: **Outlier Radar** — aplikasi watchlist kompetitor yang fokus pada video outlier, hook, dan komentar. Ini paling pas dengan free tier karena **1 call/akun/hari** untuk watchlist, lalu enrich hanya 1–2 outlier.

## Rekomendasi utama — Outlier Radar

**Untuk:** video-maker, content agency, brand social team.

**Alur harian:**
1. Watchlist 10–50 akun TikTok/YouTube.
2. 1 call/akun: `videos` TikTok atau `channel-videos` YouTube → 10 video terbaru.
3. Hitung median views kreator; tandai outlier.
4. Untuk 1–2 outlier: `comments` + `transcript` (+ `video` jika perlu).
5. Opsional Reddit: `subreddit-posts` 25 + `comments` 25 untuk pain point.
6. Output: brief berisi outlier ratio, hook/transcript, tema komentar, dan ide konten.

**Call budget:**
- 10 akun + 5 outlier = **20 call/hari**
- 50 akun = **60–65/hari**
- 100 akun = **110–115/hari**

Masih di bawah 200/hari, tetapi **50/jam** mengikat: 50 akun sudah tepat di batas satu jam, jadi sebar fetch ke 2 jam; 100 akun sebar ke 3 jam.

**Kenapa ini yang terbaik:**
- Memakai endpoint gratis paling bernilai: TikTok `videos` 10, comments 20, transcript; YouTube `channel-videos` 10, transcript + language.
- Tidak butuh follower list, sounds, trends, ads, atau download.
- Bisa reuse `monid-research` yang sudah ada: client allowlist, model, outlier ratio, report, rate-limit guard.
- Ada willingness to pay yang jelas: creator/agency membayar untuk waktu riset yang hemat.

## Runner-up — Voice-of-Customer Miner

**Untuk:** indie SaaS founder, PM, product marketer.

- Reddit: `subreddit-posts` 25 + `comments` 25 **threaded** (termasuk replies, `parentId`, `depth`) — ini kedalaman komentar terbaik di free tier.
- TikTok/YouTube: search 10–20 + comments 20 untuk video teratas; transcript untuk 1–2 video.
- Budget: sekitar **10 call/hari** untuk 3 subreddit + 2 search.
- Output: pain point, kutipan, permintaan fitur, ide konten/positioning.

## Ide lain di note

1. **Content Repurposing Studio** — transcript YouTube/TikTok → hook, short script, newsletter. 3–4 call/video.
2. **Niche Trend Radar** — search TikTok 20 + YouTube 10 + Reddit 10/25, enrich top 2. 5–8 call/hari per niche.
3. **Instagram/Visual Teardown** — posts 12–36, reels 12/halaman, comments 50. 5–7 call/akun; posts ~1 menit.
4. **B2B People Discovery** — LinkedIn search 10 orang + enrichment publik. Tanpa email/telepon.
5. **Quota-aware research workspace** — wrapper/cache/scheduler untuk workspace sendiri; bukan reseller.

## Aturan desain yang wajib

- **BYO Monid workspace.** Satu workspace hanya 200 call/hari; aplikasi multi-user tidak boleh memakai satu workspace bersama. Setiap user connect akun Monid sendiri via OAuth/API key; aplikasi menjual workflow, bukan akses API.
- **Search → filter → enrich.** Jangan panggil detail untuk semua hasil.
- **Cache + incremental.** Fetch hanya item baru; dedupe by ID.
- **`maxCost=0`.** Tidak ada fallback ke endpoint berbayar.
- **Hormati 50/jam dan reset 00:00 UTC.**
- **Jangan bangun:** reseller/proxy Monid, shared workspace multi-tenant, follower/following list, sounds/trends/ads/download, arsip historis penuh, atau produk X/Twitter free.

## Yang tidak gratis

Daftar followers/following, sounds, trending, ads, download, dan pagination dalam. **Angka** followers/following tetap gratis lewat profile/channel/user. X disebut di teks limit tetapi **tidak ada di 22 endpoint free** saat ini.

Note lengkap — constraint, call budget, 7 ide, skor, MVP 4 minggu, risiko, dan 19 sumber — ada di:

`docs/05-app-ideas-free-tier.md`

Docs index sudah diperbarui. Tidak ada live call baru; hanya docs yang berubah. `uv run pytest` tetap **99 passed**.


## Links

- Back to [[monid-tiktok-research Index]]
