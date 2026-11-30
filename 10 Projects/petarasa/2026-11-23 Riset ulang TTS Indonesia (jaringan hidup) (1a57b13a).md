---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ae50245d5-5a5c-4682-9a8f-9a4d9866998f%3Adelegate-task%3A1a57b13a-411d-4ab7-83b1-4d79196a948c"
project: "petarasa"
status: "failed"
settled: true
settled_at: "2026-11-23T11:58:08.841Z"
provider: "pi"
created: "2026-11-23T11:52:31.547Z"
updated: "2026-11-30T11:58:38.854Z"
source: "t3"
generated: true
---

# Riset ulang TTS Indonesia (jaringan hidup)

- Project: [[petarasa Index]]
- Status: `failed`
- Harness: `pi`

## Transcript

### 2026-11-23 11:52 · user

Act as the research sub-agent for this task.

Riset ulang (sekarang jaringan hidup) untuk pertanyaan: model TTS mana yang (a) mendukung bahasa Indonesia `id`, (b) jalan lokal/offline di laptop AMD Ryzen 5 5500U / 22 GB RAM / TANPA GPU NVIDIA, dan (c) lisensinya jelas boleh untuk akun komersial.

Ada file lama di `/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/video-maker/projects/petarasa/rendang/vo/RESEARCH-tts-indonesia.md` berstatus BLOCKED karena jaringan mati. **Perbarui file itu** (pertahankan struktur §1–§5, ganti status BLOCKED dengan hasil terverifikasi, dan tandai jelas mana yang masih belum terverifikasi). Jangan membuat file baru.

Metode wajib (bukti primer):
1. HF API: `https://huggingface.co/api/models/<repo>` (ambil `cardData.license`) dan `.../tree/main` (ukuran file).
2. Buktikan dukungan `id` dari ARTEFAK: tag bahasa di tokenizer/vocab (mis. `grapheme_*_expanded*.json`), `config.json`, atau file kamus fonem — bukan dari teks marketing README.
3. Cari juga lewat HF search: `https://huggingface.co/api/models?search=indonesian+tts&limit=30`, `?filter=text-to-speech&search=indonesia`, `?search=tts+id_ID`. Kalau 000, ulangi dengan jeda 5–10 s (jaringan lambat).
4. Lisensi dari LICENSE di repo GitHub atau `cardData.license`; sebut jenisnya persis.

Kandidat minimum: Piper (semua voice `id_ID`), `facebook/mms-tts-ind`, Coqui XTTS-v2, Chatterbox V2/V3, F5-TTS (+ finetune Indonesia), Fish Speech, MeloTTS, Kokoro, Bark, SpeechT5, NVIDIA NeMo, serta model komunitas Indonesia (org `indonesian-nlp`, `LazarusNLP`, `w11wo`, dan hasil pencarian).

Untuk setiap kandidat catat: repo, lisensi, bukti `id` (artefak + URL), ukuran unduhan, realistis di CPU (ya/tidak + alasan), perintah instalasi singkat kalau layak.

Kesimpulan harus tegas: apakah ada kandidat yang memenuhi (a)+(b)+(c); kalau tidak, sebut mana yang paling dekat dan apa yang menghalangi. Jangan install apa pun dan jangan unduh bobot model — metadata saja. Laporkan path file + 3 temuan teratas dalam bahasa Indonesia.

### 2026-11-23 11:52 · assistant

I'll start by reading the existing file and checking network connectivity.

### 2026-11-23 11:52 · assistant

Network is live. Running the HF API metadata sweep.


## Links

- Back to [[petarasa Index]]
