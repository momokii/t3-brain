---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A579f9c8d-9ae5-46d7-9b72-1f74c716a738%3Adelegate-task%3A036ecbe0-2a8a-4732-abcf-26acc285d119"
project: "kelanach"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-09T16:27:54.258Z"
updated: "2026-12-09T16:41:58.027Z"
source: "t3"
generated: true
---

# Riset e2e Agent Assessment Workbench

- Project: [[kelanach Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-09 16:27 · user

Act as the research sub-agent for this task.

Lakukan riset primer end-to-end untuk aplikasi **Agent Assessment Workbench** — app human-in-the-loop untuk menjalankan jasa AI Agent Security Assessment (bukan control plane ACP, bukan scanner otonom). Tujuan: menghasilkan satu dokumen riset yang layak dijadikan dasar spec produk dan handoff ke thread implementasi.

Konteks lokal yang harus dibaca dulu:
- /home/kelanach/cybersec/agent-security-product/HANDOFF.md
- /home/kelanach/cybersec/agent-security-product/docs/00-idea-e2e.md
- /home/kelanach/cybersec/agent-security-product/docs/01-product-icp-wedge.md
- /home/kelanach/cybersec/agent-security-product/docs/02-competitive-map.md
- /home/kelanach/cybersec/agent-security-product/docs/03-design-partners-discovery.md
- /home/kelanach/cybersec/agent-security-product/docs/04-mvp-spec.md
- /home/kelanach/cybersec/agent-security-product/docs/05-validation-plan-and-go-no-go.md
- /home/kelanach/cybersec/research/trending-security-opportunities-2026-12-07.md
- /home/kelanach/cybersec/research/idempotent-assessment-framework-2026-12-07.md
- /home/kelanach/cybersec/research/defensive-ai-2026-12-05.md
- /home/kelanach/cybersec/research/news-based-defensive-ai-2026-12-07.md

Pertanyaan riset yang harus dijawab:
1. Siapa pengguna dan pembeli app ini? Bandingkan AI agency, MSP/MSSP, regulated SMB, internal platform team. Apa job-to-be-done, budget line, dan pemicu pembelian?
2. Apakah masalah "assessment agent yang konsisten + evidence pack" benar-benar dibayar? Cari bukti publik: layanan assessment/red team AI, harga publik, RFQ/tender, laporan industri, studi kasus. Tandai mana bukti dan mana asumsi.
3. Peta kompetitor dan substitusi: vendor platform (Lakera/Check Point, Prompt Security/SentinelOne, HiddenLayer, Protect AI/Palo Alto, CalypsoAI, Mindgard, Adversa, Cranium, Haize, Robust Intelligence, Invariant, Galileo, dll), jasa konsultan/red team, dan open-source (ARTEX, Strix, Garak, PyRIT, promptfoo, DeepTeam, Inspect AI, AgentDojo, MCP scanner). Verifikasi status, lisensi, harga, dan posisi dengan sumber resmi.
4. Standar dan kerangka yang harus dipetakan: OWASP Agentic Top 10 2026 (ASI01-ASI10), OWASP LLM Top 10, MITRE ATLAS, NIST AI RMF + AI 600-1, EU AI Act Art. 12/14/15, ISO/IEC 42001, CSA AI Controls Matrix. Ambil dari sumber primer; jelaskan implikasi produk, bukan hanya daftar.
5. Bagaimana bentuk app yang tepat: assessment workbench vs scanner vs control plane vs jasa murni. Alur e2e dari authorization sampai retest. Apa yang harus human-in-the-loop dan apa yang boleh otomatis.
6. Arsitektur teknis minimum yang membedakan: inventory agent/MCP/tool, target adapter, isolated lab, scenario runner, evidence capture, findings, report/evidence pack, retest, audit. Bahas idempotensi run/evidence/finding/report dan batasnya.
7. MVP: scope 4-6 minggu, fitur wajib, non-goals, metrik sukses, tim/biaya, risiko. Bandingkan build vs integrate open-source.
8. Model bisnis: fixed-fee assessment, retest, evidence pack, open-core, managed service. Cari harga pembanding publik yang bisa diverifikasi.
9. Risiko dan kepatuhan: otorisasi pengujian pihak ketiga, liability, data klien, prompt injection terhadap app itu sendiri, supply chain, kredensial, egress, model non-determinisme.
10. Rekomendasi go/no-go dan 5 pertanyaan yang harus dijawab sebelum coding.

Aturan:
- Prioritaskan sumber primer: dokumentasi resmi, spesifikasi, repo source code, halaman harga vendor, publikasi regulator/standar. Web search boleh untuk menemukan, tetapi verifikasi klaim di halaman aslinya.
- Setiap klaim pasar/regulasi/harga harus punya URL dan tanggal akses. Jika tidak bisa diverifikasi, tandai "UNVERIFIED" dan jangan jadikan dasar keputusan.
- Jangan mengarang pengalaman pelanggan, harga, atau fitur kompetitor.
- Jangan menjalankan tool offensive, jangan menyentuh target nyata, jangan commit/push.
- Bahasa Indonesia untuk narasi, istilah teknis Inggris bila perlu.
- Tulis satu file Markdown ke: /home/kelanach/cybersec

… (dipotong, 4522 karakter)

### 2026-12-09 16:27 · assistant

I'll start by reading the local context documents, then verify primary sources.

### 2026-12-09 16:35 · assistant

Riset lapangan selesai. Sekarang saya menulis dokumennya.

### 2026-12-09 16:41 · assistant

Selesai. File sudah ditulis dan diverifikasi ada + terbaca.

**Path:** `/home/kelanach/cybersec/research/agent-assessment-workbench-e2e-2026-12-09.md`
**Ukuran:** 1.174 baris · 10.592 kata · 72,4 KB · 15 seksi · 40 sumber (semua `[S#]` resolve, 0 baris tabel rusak)

**5 temuan paling penting:**

1. **Yang terbukti dibayar adalah "AI pentest", bukan "evidence pack".** Harga publik terverifikasi: AI Pentest **$1.500/aplikasi** dan Hybrid **$2.800/aplikasi** (Pentest-Tools.com), AI web pentest **mulai $3.500/test** (Intruder). Tidak ada vendor AI security enterprise yang mempublikasikan harga assessment agent. Klaim bahwa konsistensi + evidence pack dibayar premium tetap **asumsi**, bukan fakta.

2. **Workbench adalah kategori murah.** AttackForge mempublikasikan **$50/$150/$300/$800 per bulan** (1–20 tester), Ghostwriter open-source. Artinya model bisnis tidak boleh bergantung pada lisensi tool; nilai ada di **jasa assessment + retest + evidence pack**, dengan ankor hipotesis $8k–20k per engagement.

3. **Tanggal AI Act bergeser — dokumen lokal salah.** Art. 113(c) setelah amandemen: high-risk **Annex III 2 Desember 2027**, **Annex I 2 Agustus 2028** (bukan 2 Agustus 2027). Aplikasi umum tetap 2 Agustus 2026. Driver 12 bulan ke depan adalah pengadaan enterprise/due diligence, bukan tenggat regulasi.

4. **Control plane sudah diambil platform.** Microsoft memposisikan Entra Agent ID + Agent 365 sebagai "enterprise control plane for managing and governing AI agents at scale"; Pax8 8os (Early Access) menggarap MSP. Ini memperkuat rekomendasi pivot dari ACP ke assessment workbench.

5. **Koreksi faktual: ARTEX bukan tool Microsoft.** Microsoft (25 Nov 2026) mendokumentasikan ARTEX sebagai **framework offensive publik** (rilis Juli 2026) yang disalahgunakan aktor ancaman — bukan framework defensive atau produk Microsoft. Dokumen lokal `trending-*`/`news-based-*` menyesatkan jika dipakai sebagai dasar spec. Bonus: NIST merilis **draft SI RMF 2.0** pada 9 Des 2026 (komentar sampai 8 Feb 2027), jadi mapping harus versioned.

**Catatan kejujuran riset:** 7 item ditandai `UNVERIFIED` (CalypsoAI, Robust Intelligence, Haize, Galileo, Dreadis, sebagian status M&A, dan tanggal press release HiddenLayer). Tidak ada RFQ/tender publik yang ditemukan; ini dicatat sebagai celah riset (G1), bukan diklaim tidak ada. Mesin pencari keyless menghasilkan query yang tidak relevan, jadi verifikasi dilakukan lewat fetch langsung ke URL resmi — keterbatasan ini ditulis di §3.6.

**Skill:** `research` (mode eksekusi langsung, bukan background agent, karena Anda meminta saya bertindak sebagai sub-agent riset). Tidak ada commit/push, tidak ada tool offensive dijalankan.


## Links

- Back to [[kelanach Index]]
