---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ad675e5a5-8413-4881-8c35-55ed3d5144d6%3Adelegate-task%3Accdbce7a-25b7-4373-94b1-2ee2dbe70bca"
project: "monid-tiktok-research"
status: "running"
settled: false
provider: "pi"
created: "2026-12-11T07:33:35.154Z"
updated: "2026-12-11T07:45:45.060Z"
source: "t3"
generated: true
---

# Monid SaaS & free tier FAQ

- Project: [[monid-tiktok-research Index]]
- Status: `running`
- Harness: `pi`

## Transcript

### 2026-12-11 07:33 · user

Act as the research sub-agent for this task.

You are a research subagent. Work only in /home/kelanach/cybersec/monid-tiktok-research. Do NOT spawn subagents, do NOT edit code, do NOT commit, do NOT create accounts/keys, and do NOT call any Monid POST /v1/run, paid endpoint, or anything requiring MONID_API_KEY. Public unauthenticated GETs and public docs only.

Research question (user is Indonesian): "Jadi aplikasi/SaaS ini tentang apa si, gunanya apa, ada free-nya ga dan jika ada limitnya apa, jika manfaatkan free apa yang bisa didapatkan, free itu by API key atau gimana?"

Context: this repo already contains prior research. Read these first as a map, not as unquestioned truth:
- /home/kelanach/cybersec/monid-tiktok-research/HANDOFF.md
- /home/kelanach/cybersec/monid-tiktok-research/docs/00-last-answer.md
- /home/kelanach/cybersec/monid-tiktok-research/docs/01-research-findings.md
- /home/kelanach/cybersec/monid-tiktok-research/docs/03-verification.md
- /home/kelanach/cybersec/monid-tiktok-research/docs/research-full.md

Then verify the key facts against PRIMARY sources, owned by the vendor/API, using curl or web fetch. Suggested:
- https://monid.ai/docs/llms.txt
- https://monid.ai/docs/api/overview.md
- https://monid.ai/docs/guide/pricing.md
- https://monid.ai/free-tiktok-api
- https://monid.ai/free-tiktok-mcp
- https://api.monid.ai/public/v1/stats
- https://api.monid.ai/public/v1/categories
- https://api.monid.ai/public/v1/endpoints?q=tiktok&tags=free
- https://api.monid.ai/public/v1/providers/sft/endpoints/free/tiktok/search
- https://monid.ai/legal/terms and /legal/privacy
- https://github.com/monid-ai/monid and its connectors/ids.lock.json (only if needed for the "open source" boundary)
Record the actual access date with `date -u`.

Deliverable: create exactly one new Markdown file:
/home/kelanach/cybersec/monid-tiktok-research/docs/04-saas-free-tier-faq.md
Also update /home/kelanach/cybersec/monid-tiktok-research/docs/README.md so the index lists the new file (match the existing table format).

The note must be in Indonesian, concise but complete, and answer these explicitly:
1. Apa Monid itu: gateway tool/data untuk agent, bukan LLM router; satu API key/saldo; interface REST/MCP/CLI/dll. Bedakan Monid (SaaS) dari toolkit lokal `monid-research` di repo ini.
2. Gunanya apa: search/scrape/social data/enrichment dll, dan apa yang BUKAN kegunaannya.
3. Apakah ada free tier: ya/tidak, endpoint mana, harga $0, apakah free tier permanen atau trial credit. Bedakan free tier dari free credit $1.
4. Limit free tier persis: 50/jam, 200/hari per workspace, 300/hari untuk semua endpoint `sft`; apakah shared lintas platform; reset 00:00 UTC; apakah hasil kosong dihitung; apakah limit per API key, per workspace, atau per akun. Jelaskan dengan hati-hati dan tandai jika ada yang tidak eksplisit di sumber.
5. Kalau memanfaatkan free, apa yang didapat: untuk tiap 6 endpoint TikTok (`search`, `profile`, `videos`, `video`, `comments`, `transcript`), data/field utama dan kedalaman (20 hasil search, 10 video/akun, 20 komentar top-level, transcript + timestamp, dll). Sebutkan yang TIDAK gratis (followers, following, sounds, trending, ads, download, pagination dalam).
6. "Free itu by API key atau gimana": butuh akun Monid + API key atau OAuth MCP; bukan API key TikTok; klaim marketing "no API key" artinya tanpa key TikTok; key/workspace scope; free tier tetap lewat key/workspace; cara MCP OAuth. Jelaskan alur praktis untuk memakai free tier dari CLI/toolkit ini (`MONID_API_KEY`, `maxCost=0`, 6 endpoint allowlist, rate-limit guard lokal).
7. Batas/risiko singkat: ToS (no doxing/eligibility/sensitive data/resale/substitute), prompt injection dari output TikTok, privasi/provider, snapshot angka bisa berubah.
8. Bagian "Yang belum terverifikasi" dan "Sumber" dengan URL primer + tanggal akses. Setiap klaim penting harus punya sitasi inline ke sumbernya.

Rules:
- Do not present prior notes as primary evidence; cite the vendor URL for each claim. If 

… (dipotong, 4555 karakter)

### 2026-12-11 07:33 · assistant

I'll start by reading the existing research as a map, then verify against primary sources.

### 2026-12-11 07:33 · assistant

Now let me verify against primary sources live.

### 2026-12-11 07:41 · assistant

All primary sources are reachable and the key facts check out — with two corrections to the prior notes (profile *does* return follower/following counts; free tier is explicitly "permanent"). Writing the FAQ now.


## Links

- Back to [[monid-tiktok-research Index]]
