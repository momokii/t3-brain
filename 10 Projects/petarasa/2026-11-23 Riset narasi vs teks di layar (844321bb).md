---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Aee190fe6-3a1b-408a-9158-e88c9ed57621%3Adelegate-task%3A844321bb-3858-4c84-811e-397c3bb7241b"
project: "petarasa"
status: "completed"
settled: true
settled_at: "2026-11-23T16:04:32.181Z"
provider: "pi"
created: "2026-11-23T15:59:12.908Z"
updated: "2026-11-30T16:04:44.937Z"
source: "t3"
generated: true
---

# Riset: narasi vs teks di layar

- Project: [[petarasa Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-23 15:59 · user

Act as the research sub-agent for this task.

Riset singkat (target: selesai < 15 menit) dengan pertanyaan sempit:

Pada video pendek 22 detik yang punya teks di layar, apakah voice-over sebaiknya MEMBACA teks itu, atau menambah informasi lain? Cari dasar dari sumber primer.

Sumber primer yang harus dicek (bukan blog rangkuman):
1. Prinsip multimedia Mayer — "redundancy principle" — dari paper/bab aslinya (Mayer & Moreno; Mayer 2009 "Multimedia Learning"), termasuk kondisi batas (kapan teks di layar justru membantu, mis. tanpa gambar, pembelajar non-native, kecepatan lambat).
2. WCAG 2.2: success criteria 1.2.2 (captions), 1.2.3/1.2.5 (audio description), 1.4.1, plus catatan bahwa teks di layar tidak otomatis menggantikan narasi.
3. Pedoman platform/a11y resmi: TikTok accessibility, YouTube "captions/audio" help, Meta Reels accessibility — apakah menyarankan caption = transkrip narasi.
4. Kalau ada: pedoman editorial/broadcast (BBC Editorial Guidelines, NPR Training) soal "don't read what's on screen".
5. Riset short-form: data completion/retention yang berkaitan dengan duplikasi teks-narasi (hanya kalau ada sumber primer/peer-review; kalau tidak ada, tulis "tidak ada bukti primer").

Keluaran: satu file Markdown di
`/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/video-maker/projects/petarasa/rendang/vo/RESEARCH-narration-vs-onscreen.md`
berisi: (a) ringkasan 3–5 baris, (b) tabel temuan: klaim | sumber primer (URL) | implikasi untuk video kita, (c) rekomendasi konkret: apa yang sebaiknya diucapkan VO bila teks layar sudah memuat klaimnya — termasuk pola "teks = klaim, VO = konteks/mekanisme/angka", (d) daftar sumber URL. Setiap klaim harus menempel ke URL. Tandai jelas mana yang tidak bisa diverifikasi.

Jangan install apa pun, jangan ubah file lain. Laporkan path file + 3 temuan teratas dalam bahasa Indonesia.

### 2026-11-23 15:59 · assistant

I'll research this, starting with the primary sources.

### 2026-11-23 16:04 · assistant

Selesai. Satu file baru, tidak ada file lain yang disentuh (`projects/` memang gitignored, jadi `git status` bersih).

**Path:** `projects/petarasa/rendang/vo/RESEARCH-narration-vs-onscreen.md` (135 baris, 30 URL sumber)

**Tiga temuan teratas:**

1. **Jangan bacakan, tapi jangan juga buang teksnya.** Mayer & Moreno (2003, PDF terbaca penuh) mendefinisikan *redundancy effect*: narasi saja lebih baik daripada narasi + teks layar identik, effect size **.69** (review Mayer 2017: **d = .87**). Namun tiga kondisi batas yang relevan justru lolos semua di video kita: tanpa animasi/grafik, teks yang sama **membantu** (Moreno & Mayer 2002, hlm. 49); teks 2–3 kata kunci di dekat elemen visual menaikkan retensi d = .47–.70 (Mayer & Johnson 2008); dan untuk penonton bukan penutur asli, narasi + teks mengalahkan narasi saja — "in contrast to the redundancy effect" (Lee & Mayer 2018, pelajar Korea + video Inggris). Jadi yang harus dihapus adalah **duplikasi kata**, bukan teksnya.

2. **WCAG menuntut arah yang berlawanan dari dugaan.** W3C WAI, halaman *Description of Visual Information*: "all text in the video should be included in the main audio … The text does not have to be included verbatim … yet all of the information conveyed by the text needs to be available in the main audio." SC 1.2.2/1.2.3/1.2.5 karenanya melarang memindahkan klaim dari layar ke VO saja. Pola yang legal: **klaim sama, kalimat berbeda, plus mekanisme**.

3. **Caption = transkrip audio, bukan salinan teks layar.** YouTube ("text of what is said"), TikTok (auto caption ditranskrip otomatis; TTS untuk pengguna tunanetra), Meta (ASR "from a raw audio signal"), dan BBC Subtitle Guidelines §2.1 "Prefer verbatim … as much access to the soundtrack as you possibly can" — semuanya berakar pada audio. VO yang hanya mengulang teks layar membuat soundtrack kosong makna.

**Yang saya tandai TIDAK TERVERIFIKASI di §5:** kondisi batas "tempo lambat" (tidak ada pernyataan Mayer yang eksplisit); pedoman "don't read what's on screen" dari BBC/NPR (tidak ditemukan — jangan dikutip sebagai standar tertulis); dan **tidak ada bukti primer** untuk data completion/retention short-form vs duplikasi teks–narasi (semua angka beredar dari blog vendor). Gernsbacher 2015 hanya metadata (PMC memblokir dengan captcha) — isinya tidak saya kutip.

Skill yang dipakai: `research` (pola bukti-sitasi), `documentation-and-adrs` (format dokumen).


## Links

- Back to [[petarasa Index]]
