---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Af25484be-23e1-4008-9142-c59704fae323%3Adelegate-task%3Abf31ec35-4c26-4600-a5eb-36220aca7cff"
project: "kelanach"
status: "running"
settled: false
provider: "pi"
created: "2026-12-11T02:38:20.803Z"
updated: "2026-12-11T02:45:51.569Z"
source: "t3"
generated: true
---

# Riset e2e Monid + TikTok API

- Project: [[kelanach Index]]
- Status: `running`
- Harness: `pi`

## Transcript

### 2026-12-11 02:38 · user

Act as the research sub-agent for this task.

Riset primer end-to-end tentang **Monid** (https://monid.ai, GitHub monid-ai/monid, X @MonidHQ), termasuk klaim post X: https://x.com/MonidHQ/status/2130748731532407075 (“Free TikTok API”).

Tujuan: satu dokumen riset yang menjawab apa tool ini, cara kerja, API/MCP/CLI, harga, lisensi, self-host, keamanan/privasi, batasan, dan **possibilitas pemanfaatan konkret**—bukan hanya ringkasan marketing.

Sumber wajib dibaca:
- https://x.com/MonidHQ/status/2130748731532407075 (post asli; fetch berhasil tanpa login)
- https://github.com/monid-ai/monid (README, LICENSE, DEVELOPMENT.md, config.yml, connectors/, engine/)
- https://monid.ai/llms.txt dan https://monid.ai/docs/llms.txt
- https://monid.ai/tools/tiktok.md (202 endpoint TikTok; harga; sample)
- https://monid.ai/docs/guide/how-it-works.md
- https://monid.ai/docs/guide/pricing.md
- https://monid.ai/docs/guide/quickstart-mcp.md
- https://monid.ai/docs/guide/quickstart-api.md
- https://monid.ai/docs/guide/quickstart-cli.md
- https://monid.ai/docs/guide/quickstart-skill.md
- https://monid.ai/docs/guide/pay-with-x402.md
- https://monid.ai/docs/api/overview.md
- https://monid.ai/docs/api-reference/discover/semantic-endpoint-search-ranked-cards.md
- https://monid.ai/docs/api-reference/inspect/get-full-endpoint-details.md
- https://monid.ai/docs/api-reference/runs/start-an-endpoint-run.md
- https://monid.ai/docs/api-reference/runs/get-a-run.md
- https://monid.ai/docs/api-reference/wallet/get-the-live-wallet-balance.md
- https://monid.ai/docs/examples/audience-research/tiktok-outliers.md
- https://monid.ai/docs/integrations/overview.md
- https://monid.ai/SKILL.md
- https://monid.ai/.well-known/api-catalog
- https://monid.ai/.well-known/agent-skills/index.json

Pertanyaan yang harus dijawab:
1. Definisi produk: apa itu “OpenRouter for agent tools”? Apa yang dirutekan, apa yang tidak.
2. Katalog: berapa provider/endpoint (snapshot tanggal), kategori, sosial (TikTok/IG/Reddit/YouTube/LinkedIn), data lain.
3. Cara kerja: discover → inspect → run; synchronous vs async; polling; webhook; failover; health/latency; pagination; error codes.
4. Interface: MCP (Streamable HTTP), Skill, CLI, REST API, OAuth, x402. Contoh request/response nyata dari docs.
5. TikTok: 202 endpoint, jenis data (profile, videos, comments, followers, search, trends, transcript, ads), harga per endpoint, sample response, batas/rate limit.
6. Klaim “Free TikTok API”: apakah benar gratis? Bedakan free credit, pay-per-call, no subscription, dan biaya nyata. Jangan ulangi marketing tanpa verifikasi.
7. Lisensi/open source: MIT untuk apa? Apakah engine/connector layer bisa self-host penuh? Apa yang tetap hosted/closed (billing, catalog, routing)?
8. Harga: model per call/per result/per unit, markup, free credit, held funds, top-up, budget/run caps, x402.
9. Keamanan/privasi: API key, OAuth, data yang dikirim ke Monid/provider, PII, retention, ToS, scraping legality, prompt injection via tool output, supply chain.
10. Batasan: bukan action platform (write ke SaaS), bukan browser agent, bukan LLM router; rate limits; data freshness; provider dependency; lock-in.
11. Possibilitas pemanfaatan konkret, diprioritaskan:
   - content research/trend analysis untuk video-maker (TikTok outliers, transcripts, comments, sounds);
   - social listening/competitive analysis;
   - research enrichment untuk produk/agent;
   - OSINT/security use case yang sah (bukan doxxing);
   - integrasi ke Pi/OpenCode/Claude/Cursor via MCP;
   - membangun produk di atas Monid vs integrasi langsung.
   Untuk tiap use case: input, endpoint, output, biaya indikatif, risiko, dan apakah layak.
12. Rekomendasi: pakai Monid untuk apa, jangan untuk apa, dan eksperimen 1 hari/1 minggu yang bisa dilakukan.

Aturan:
- Prioritaskan sumber primer; verifikasi klaim di halaman aslinya.
- Jangan mengarang harga, fitur, atau batas. Tandai `UNVERIFIED` jika tidak bisa dicek.
- Jangan memakai API key, jangan mendaftar akun, jangan me

… (dipotong, 4694 karakter)

### 2026-12-11 02:38 · assistant

I'll start by checking available tools for fetching web content, then work through the primary sources.


## Links

- Back to [[kelanach Index]]
