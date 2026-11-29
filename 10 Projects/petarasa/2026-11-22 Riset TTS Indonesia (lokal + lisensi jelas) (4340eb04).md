---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ad2d57ed3-1194-48b0-93c5-b51019184d5f%3Adelegate-task%3A4340eb04-c36f-411a-a2af-4549305ab153"
project: "petarasa"
status: "completed"
settled: true
settled_at: "2026-11-22T17:38:02.354Z"
provider: "pi"
created: "2026-11-22T17:27:10.173Z"
updated: "2026-11-29T17:38:18.110Z"
source: "t3"
generated: true
---

# Riset TTS Indonesia (lokal + lisensi jelas)

- Project: [[petarasa Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-22 17:27 · user

Act as the research sub-agent for this task.

Riset (read-only, tanpa instalasi dan tanpa unduhan model besar) untuk satu pertanyaan sempit:

Apakah ada model TTS yang (a) mendukung bahasa Indonesia (`id`), (b) bisa jalan lokal/offline, dan (c) lisensinya jelas boleh untuk akun komersial?

Ini untuk akun video Indonesia "petarasa". Batasan mesin: laptop AMD Ryzen 5 5500U (6C/12T), 22 GB RAM, TANPA GPU NVIDIA. Jadi catat juga apakah realistis di CPU.

Metode yang WAJIB (bukti primer, bukan artikel sekunder):
1. Hugging Face API untuk model card dan daftar file: `https://huggingface.co/api/models/<repo>` dan `.../tree/main`. Baca `cardData.license` dan tabel bahasa di README.
2. Verifikasi dukungan bahasa dari ARTEFAK, bukan klaim: tag bahasa di tokenizer (mis. file `grapheme_*_expanded*.json` untuk Chatterbox) atau `config.json`/`vocab` yang memuat daftar bahasa. Kalau ragu, tulis "tidak terverifikasi".
3. Lisensi dari file LICENSE/card, sebutkan jenisnya (MIT/Apache/CC-BY/CC-BY-NC/CPML/GPL).
4. Kalau API HF membalas 000/rate-limit, ulangi dengan jeda; jangan mengarang nama repo — pakai id repo yang benar-benar ada.

Kandidat yang harus dicek minimal: Piper (semua voice `id_ID`), `facebook/mms-tts-ind`, Coqui XTTS-v2 + model `id` di Coqui TTS, Chatterbox V2/V3, F5-TTS (+ finetune Indonesia), Fish Speech, MeloTTS, Kokoro-82M, Bark (suno), SpeechT5 (microsoft), NVIDIA NeMo model id, serta repo komunitas Indonesia (mis. org `indonesian-nlp`, `LazarusNLP`, `w11wo`) dan hasil pencarian HF "indonesian tts" / "tts id".

Keluaran: satu file Markdown di
`/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/video-maker/projects/petarasa/rendang/vo/RESEARCH-tts-indonesia.md`
berisi: tabel (model, repo, lisensi, bukti dukungan `id`, ukuran unduhan, realistis di CPU, catatan), lalu kesimpulan tegas (ada/tidak ada kandidat yang memenuhi a+b+c), lalu daftar sumber berupa URL. Setiap klaim harus menempel ke URL sumbernya.

Jangan mengubah file lain, jangan install apa pun, jangan unduh bobot model. Kalau selesai, laporkan path file + 3 temuan teratas dalam bahasa Indonesia.

### 2026-11-22 17:27 · assistant

I'll start by checking the target directory and the HF API for candidates.

### 2026-11-22 17:29 · assistant

Network appears blocked. Let me diagnose before concluding.

### 2026-11-22 17:30 · assistant

No egress found. Per the mandate I'll retry HF with delays, and confirm whether *any* host is reachable.

### 2026-11-22 17:34 · assistant

Network fully blocked (3 attempts, all `000`). Let me gather local context so the doc is actionable, then write it.

### 2026-11-22 17:34 · assistant

BRAND.md §8 already records a prior Piper survey. Let me check whether Piper and its voices are actually on disk — that would be primary local evidence.

### 2026-11-22 17:34 · assistant

Piper voice model is on disk. Let me inspect the artifact itself (language tags, phonemes) and any local trace of its origin.

### 2026-11-22 17:36 · assistant

Network is conclusively blocked. I'll write the deliverable with strict verification labels — local artifacts are primary evidence; everything else marked `TIDAK TERVERIFIKASI`.

### 2026-11-22 17:37 · assistant

File ditulis. Rangkuman:

**Path:** `projects/petarasa/rendang/vo/RESEARCH-tts-indonesia.md` (240 baris)

**Blocker yang harus kamu tahu duluan:** mesin ini **tanpa egress jaringan sama sekali**. HF API dicoba 3× berjeda (30 s, 60 s) → `000` semua; IPv6 `Network is unreachable`, IPv4 timeout; `github.com`, `pypi.org`, `hf-mirror.com`, `1.1.1.1`, `google.com` semua `000`; `web_fetch`/`web_search` juga `fetch failed`. DNS jalan, jadi ini blokir keluar, bukan DNS. Item 1 dan 3 mandat (card, `cardData.license`, `tree/main`, LICENSE) **tidak bisa dijalankan**, jadi tidak ada satu baris tabel yang saya klaim terverifikasi daring — semua lisensi berlabel klaim + `TIDAK TERVERIFIKASI`, dan §4 berisi perintah `curl` siap-jalan untuk menutupnya.

**Tiga temuan teratas:**

1. **Piper `id_ID-news_tts-medium` lolos (a)+(b) dengan bukti artefak, bukan README.** Config voice di disk menyatakan `language: {code: id_ID, family: id, name_native: "Bahasa Indonesia"}`, `espeak.voice: "id"`, dan 161 entri `phoneme_id_map`; modelnya 62.950.044 B (60 MiB) dan **pernah jalan di mesin ini** — 18 take `hook/peta/f1/f2/f3/end` di `rendang/assets/voice/piper-take/` (PCM 22.050 Hz mono). Jadi satu-satunya penghalang tinggal (c): lisensi voice. `strings` pada `.onnx` tidak memuat metadata lisensi apa pun, dan `BRAND.md:127–128` sudah menandainya "See URL → NOT VERIFIED".

2. **Jurang lisensi: yang bersih lisensinya tidak punya `id` yang layak, yang punya `id` lisensinya kabur/non-komersial.** Menurut kartu masing-masing (belum saya verifikasi): MMS `facebook/mms-tts-ind` = CC-BY-NC, XTTS-v2 = CPML (dan `id` tidak termasuk 17 bahasanya), Fish Speech = CC-BY-NC-SA. Sebaliknya Kokoro (Apache-2.0, tanpa fonem `id` — sudah tercatat di `BRAND.md:124`), MeloTTS (MIT, tanpa `id`), SpeechT5 (MIT, LibriTTS Inggris). Chatterbox: MIT tapi daftar bahasanya memuat Melayu `ms`, bukan `id` — perlu dibuktikan dari file `grapheme_*_expanded*.json`, bukan README.

3. **Dua konflik internal akun yang lebih mendesak daripada pilihan TTS.** (i) `BRIEF.md:11` melarang "suara orang", tetapi `BRAND.md:121–123` justru mengizinkan VO direkam pemilik — dua-duanya kontrak, salah satu harus menang sebelum VO dibuat. (ii) `publish/rendang.md:70` masih menulis "Voice-over: belum ada", padahal `assets/voice/narration.wav` (44,1 kHz mono, tepat 22,000 s) dan `narration.m4a` sudah ada, dan `index.html:110` sudah memuat `<audio id="vo" src="assets/voice/narration.m4a">`. Asal narasi itu harus jelas sebelum terbit karena menentukan klaim lisensi.

Saran di dokumen: untuk video yang terbit, jalur aman tetap rekaman pemilik; Piper hanya placeholder sampai lisensi voice-nya terbaca. Tidak ada instalasi, tidak ada unduhan bobot, dan tidak ada file lain yang diubah (`git status` kit bersih; `script.json` utuh).

Skill: `research` (mandat sumber primer — sebagian besar tidak dapat dijalankan karena jaringan mati).


## Links

- Back to [[petarasa Index]]
