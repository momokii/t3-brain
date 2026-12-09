---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A579f9c8d-9ae5-46d7-9b72-1f74c716a738%3Adelegate-task%3Af005d7bc-392f-4995-94a2-fdcddfd3d28e"
project: "kelanach"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-09T16:22:37.167Z"
updated: "2026-12-09T16:55:28.488Z"
source: "t3"
generated: true
---

# Riset e2e Agent Assessment Workbench

- Project: [[kelanach Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-09 16:22 · user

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

### 2026-12-09 16:22 · assistant

I'll start by reading the local context files, then verify external claims against primary sources.

### 2026-12-09 16:55 · assistant

**File:** `/home/kelanach/cybersec/research/agent-assessment-workbench-e2e-2026-12-09.md`
**Baris:** 1.575 · **Ukuran:** 104.961 byte
**Verifikasi:** `test -f` + `test -s` lolos; `wc -l` = 1.575; `read` berhasil membaca isi file; 65 referensi `[S…]` dan 14 referensi `[L…]` semuanya terdefinisi.

**5 temuan paling penting:**

1. **Permintaan yang terbukti dibayar ada di lapisan pemerintah/assurance, belum di agency/SMB.** NIST membayar $323.943,85 (AI red team event support) dan $109.908 (AI red-teaming planning); USMC TECOM $500.000 (LLM AI assurance testing, 2026–2027); EU Commission mencatat kontrak €7.373.017,5. Tidak ada harga/kontrak/studi kasus publik yang menunjukkan agency 5–50 orang membayar $4.500–$7.500 untuk assessment agent.

2. **“Evidence” sudah menjadi table stakes, tetapi “evidence per klien untuk agency/MSP” belum dikemas.** Cranium (AI Cards), Mindgard (“Evidence-Backed”), dan Pillar/Vanta sudah menjual evidence/attestation. Di homepage enam vendor agent-security yang dicek, tidak ada yang menyebut MSP, white-label, atau multi-tenant. Celahnya bergeser ke workflow + multi-client + retest.

3. **Scanner dan MCP proxy terkomoditisasi, bahkan digratiskan.** Promptfoo (sejak 9 Mar 2026 bagian dari OpenAI) tetap MIT, memberi 10.000 probes/bulan gratis, dan punya MCP Proxy. Strix, Garak, PyRIT, DeepTeam, Inspect AI, AgentDojo, dan Snyk Agent Scan menutup banyak primitif. Moat harus di otorisasi, bukti yang bisa diverifikasi, report yang diterima klien, dan retest—bukan deteksi.

4. **EU AI Act dan standar lain sering dipakai terlalu jauh.** Art. 12/14/15 hanya untuk high-risk; tanggal bergeser: general application 2 Agu 2026, Annex III high-risk 2 Des 2027, Annex I 2 Agu 2028. OWASP Agentic/LLM dan MITRE ATLAS adalah taksonomi/pengetahuan, bukan sertifikasi. Bahasa produk harus “mendukung evidence untuk kontrol X”, bukan “compliant”.

5. **Rekomendasi: CONDITIONAL GO untuk Agent Assessment Workbench + paid assessment; NO-GO untuk control plane ACP penuh atau scanner otonom sekarang.** Gate: 2 deposit/LOI, 3 design partner, 1 evidence pack diterima klien/auditor, dan 1 review hukum/otorisasi. Ini adalah perubahan arah dari dokumen ACP sebelumnya: workbench dulu, control plane nanti.

**Caveat:** tidak ada interview pelanggan dalam riset ini, jadi WTP agency/SMB tetap hipotesis. Status CalypsoAI, Haize, dan Robust Intelligence ditandai **UNVERIFIED**; akuisisi Galileo oleh Splunk juga tanpa tanggal terverifikasi.

**Skills:** `research`, `verification-before-completion`.


## Links

- Back to [[kelanach Index]]
