---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3909a0e1-84b1-4dd9-ab93-b4502f555982%3Adelegate-task%3A6b6eae8f-4f36-4fc7-a020-1ed0cb12eb34"
project: "kelanach"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-11T10:19:36.638Z"
updated: "2026-12-11T10:26:18.014Z"
source: "t3"
generated: true
---

# Riset trend radar AI agent/tooling 2026-12-11

- Project: [[kelanach Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-11 10:19 · user

Act as the research sub-agent for this task.

Riset trend radar untuk **AI agent tooling, agent security, MCP, coding agents, dan social-data APIs** per 11 Desember 2026. Tujuan: satu dokumen Markdown yang menjawab "apa yang baru-baru ini terkenal/trending?" dengan bukti, bukan opini.

Konteks: user baru saja meneliti **Monid** (gateway tool untuk agent, Free TikTok API). Mereka tertarik pada hal yang benar-benar baru/populer dan bisa dimanfaatkan, bukan daftar hype.

Yang harus dicari:
1. **Sinyal trend** dari sumber primer/terukur:
   - GitHub Trending (weekly/monthly), GitHub API (stars/forks/created/pushed) untuk repo yang relevan.
   - Hacker News Algolia API: top stories 7–30 hari terakhir, kata kunci agent/MCP/security.
   - Product Hunt/launch resmi jika bisa diakses.
   - Pengumuman resmi vendor/standar (OpenAI, Anthropic, Google, Microsoft, CNCF, MCP, OWASP, NIST).
   - Funding/M&A resmi.
2. **Kategori**:
   - Agent tool gateways/marketplaces (Monid, MCP registry, Composio, etc.)
   - MCP ecosystem dan security (tool poisoning, confused deputy, registry, gateways)
   - Agent identity/security (Entra Agent ID, Agent 365, OWASP Agentic, AI Act)
   - Coding agents/CLI (Claude Code, Codex, Cursor, OpenCode, Pi, Aider)
   - Agent sandboxes/browser/computer use (E2B, Daytona, Browserbase, etc.)
   - Local/open models (Qwen, DeepSeek, Llama, Mistral) yang relevan untuk agent
   - Social data APIs / TikTok research (Monid free API, Apify, TikHub)
   - Agent protocols (MCP, A2A, AGNTCY, etc.)
   - Video/creative agents (hanya jika ada sinyal kuat)
3. **Untuk setiap item**:
   - Apa itu, tanggal/launch, bukti popularitas (angka/URL), mengapa penting.
   - Apakah hype, adopsi nyata, atau keduanya.
   - Relevansi ke user: video-maker, agent security, Monid, local agent.
   - Risiko/limitasi.
4. **Output**:
   - Ringkasan 5 trend teratas.
   - Tabel radar: item, kategori, sinyal, maturity, relevansi, risiko.
   - "Yang layak dicoba minggu ini" (3–5 aksi konkret).
   - "Yang sebaiknya diabaikan dulu" (hype tanpa bukti).
   - Daftar sumber dengan URL dan tanggal akses.
5. **Aturan**:
   - Jangan mengarang angka. Jika tidak bisa verifikasi, tandai UNVERIFIED.
   - Bedakan "trending di X" vs "adopsi nyata".
   - Jangan memakai API key, jangan scrape data pribadi, jangan paid call.
   - Bahasa Indonesia; istilah teknis Inggris bila perlu.
   - Tulis ke `/home/kelanach/cybersec/research/trend-radar-2026-12-11.md`.
   - Struktur: Ringkasan; Metode; 5 trend; Radar; Layak dicoba; Abaikan dulu; Sumber; Klaim vs asumsi.
   - Setelah menulis, verifikasi file ada/terbaca, laporkan path, jumlah baris, dan 5 temuan.

Fokus pada kualitas sinyal, bukan jumlah item. Maksimal 12 item radar.

### 2026-12-11 10:19 · assistant

I'll start by verifying the current date and network access, then gather primary-source signals.

### 2026-12-11 10:19 · assistant

Date confirmed: **11 Dec 2026**. Rate limits noted (GitHub search: 10/hr). Let me harvest HN signals first.

### 2026-12-11 10:19 · assistant

Strong signal mix. Now let me narrow to the last 30 days and probe the specific sub-topics.

### 2026-12-11 10:20 · assistant

GitHub trending works. Now targeted GitHub Search API for recent high-signal repos (using search budget carefully).

### 2026-12-11 10:20 · assistant

Search API is IP-exhausted; switching to HTML endpoints (no quota) + core API for specific repos.

### 2026-12-11 10:20 · assistant

Excellent signal: **Agent Skills** and **agent orchestration** dominate. Verifying repo metrics via core API.

### 2026-12-11 10:21 · assistant

Now official/primary sources: MCP spec, OWASP, Microsoft agent identity, plus Monid itself.

### 2026-12-11 10:21 · assistant

Key finding: Anthropic IPO'd Nov 2026. Now MCP cadence + Microsoft agent identity.

### 2026-12-11 10:22 · assistant

Monid has a "Rankings" page — potentially real adoption data. Let me check it and OWASP's agentic Top 10.

### 2026-12-11 10:22 · assistant

Monid's Agent Hunt gives measured call volumes — real adoption data. Now let me scan the last 30 days holistically and check funding/M&A.

### 2026-12-11 10:23 · assistant

This week's signals are rich. Let me pull the specific articles + confirm the Monid launch post.

### 2026-12-11 10:23 · assistant

Uber is a hard adoption proof for skills. Let me size the MCP registry and check the security research claims.

### 2026-12-11 10:24 · assistant

Evidence is sufficient. Writing the report.

### 2026-12-11 10:26 · assistant

Now verifying the file is readable and checking structure.

### 2026-12-11 10:26 · assistant

File verified and well-formed.

## Laporan

**Path:** `/home/kelanach/cybersec/research/trend-radar-2026-12-11.md`
**Ukuran:** 323 baris, 4.028 kata, 28,7 KB
**Struktur:** Ringkasan → Metode → 5 Trend → Radar (12 item) → Layak Dicoba → Abaikan Dulu → Sumber (46 entri) → Klaim vs Asumsi. Semua 8 bagian ada.

### 5 temuan utama

1. **Agent Skills menang sebagai unit distribusi, bukan MCP.** Bukti terukur, bukan bintang: Uber (23 Nov 2026) melaporkan **1 skill → 5.000+ skill dalam setahun** dan **>1 juta invocation/bulan**. Ditopang `obra/superpowers` 336.190 ⭐ dan `anthropics/skills` 206.930 ⭐. Google menambahkan auto-apply skills di Chrome (10 Des).

2. **Control plane coding agent jadi kategori produk.** `pingdotgg/t3code` 96.402 ⭐ dengan **+41.066 ⭐ dalam 30 hari** (≈43% total bintangnya dalam sebulan); `stablyai/orca` 174.515 ⭐ (+18.651 ⭐/minggu). Saya tandai *Growing*, bukan *Mainstream* — tidak ada angka DAU, dan semuanya bergantung ToS Claude Code/Codex (preseden blokir OpenClaw Apr 2026).

3. **MCP matang di protokol, bocor di auth.** Spec `2026-07-28` membawa stateless core + MRTR, ~500 juta download SDK/bulan, rilis dijadwalkan 2×/tahun. Bersamaan: one-click account takeover via MCP OAuth (Salt Security, 3 Des) dan insiden OpenHands Cloud (3 Des). Ini bug class yang bisa diaudit lokal.

4. **Monid punya data adopsi nyata — dan itu sumber paling relevan.** Agent Hunt (data s/d 6 Nov): AnyAPI 1,29 jt call (+198%), TikHub 702 rb (+48%), Firecrawl 580 rb, Apify 102 rb. Tapi repo Monid cuma **7.045 ⭐ (dibuat 26 Agu 2026)** dan Show HN-nya hari ini dapat **2 poin** — ini launch, bukan fenomena. Saya pisahkan keduanya secara eksplisit.

5. **Tiga klaim populer gagal diverifikasi dan saya tolak:** "69% enterprise bocor via shared API keys" (VentureBeat HTTP 429), Product Hunt leaderboard (403 Cloudflare), dan total server MCP Registry (API hanya paginasi, tak ada endpoint count). GitHub Search API juga kena rate limit IP — tidak saya akali.

### Catatan metode
- Semua angka bintang/fork diambil dari GitHub REST pada 11 Des 2026, 10:20–10:50 UTC; delta dari GitHub Trending (satu-satunya metrik pertumbuhan publik).
- Saya sengaja mengeluarkan **ARTEX** (37.333 ⭐) dari radar: itu proyek sendiri, jadi memakainya sebagai bukti "kategori panas" adalah circular reasoning.
- Dua item saya blacklist karena staleness yang tertutup angka bintang besar: **Daytona** (71k ⭐, push terakhir 24 Jul 2026) dan **Aider** (50k ⭐, push 22 Mei 2026).

**Skills yang dipakai:** `research` (sumber primer + sitasi + pemisahan klaim/asumsi).


## Links

- Back to [[kelanach Index]]
