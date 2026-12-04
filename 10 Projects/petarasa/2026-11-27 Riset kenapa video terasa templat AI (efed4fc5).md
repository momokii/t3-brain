---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A43f31004-5537-4328-9517-6d970feaf18c%3Adelegate-task%3Aefed4fc5-cf81-4c61-821c-c0a5c77856f6"
project: "petarasa"
status: "completed"
settled: true
settled_at: "2026-11-27T16:20:39.620Z"
provider: "pi"
created: "2026-11-27T16:09:03.850Z"
updated: "2026-12-04T16:20:52.944Z"
source: "t3"
generated: true
---

# Riset: kenapa video terasa templat/AI

- Project: [[petarasa Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-27 16:09 · user

Act as the research sub-agent for this task.

Riset dengan pertanyaan sempit, target selesai < 20 menit:

Mengapa video informasi vertikal 20–30 detik terasa "dibuat AI / templat" dan bukan "diedit manusia profesional"? Cari patokan konkret (angka/durasi/spesifikasi), bukan tips umum.

Sumber primer yang harus dicek (bukan blog rangkuman):
1. Spesifikasi gerak & pacing resmi: Material Motion (motion.google.com / m3.material.io), Apple HIG Motion, dan kalau ada: panduan broadcast (BBC Motion Graphics Guidelines), Netflix / YouTube / TikTok creative best-practice docs resmi.
2. Angka pacing yang bisa dipertanggungjawabkan: rata-rata shot length (ASL) untuk konten pendek, aturan "cut on action", batas maksimum satu shot statis sebelum perhatian turun — dari sumber akademik/broadcast, bukan vendor blog.
3. Tipografi & layout untuk video: Netflix Timed Text Style Guide (ukuran, safe area, kontras), BBC Subtitle Guidelines, dan spesifikasi tipografi broadcast.
4. Suara sintetis: bukti peer-review tentang apa yang membuat TTS terasa "robotik" (variasi F0/pitch contour, durasi fonem, jeda, jitter), dan apakah mengganti voice/kecepatan/intonasi punya efek terukur. Cari juga "uncanny valley" suara sintetis (meta-analisis bila ada).
5. Ciri visual yang membuat orang menilai "AI-generated" — hanya kalau ada studi peer-review; kalau tidak ada, tulis "tidak ada bukti primer".

Keluaran: SATU file Markdown di
`/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/video-maker/projects/petarasa/rendang/vo/RESEARCH-craft-shortform.md`
berisi: (a) ringkasan 5 baris, (b) tabel: patokan | angka/spesifikasi persis | sumber primer URL | implikasi untuk video 22 detik kita, (c) 10 perubahan konkret berurutan prioritas yang bisa langsung diterapkan (mis. "shot maksimal X detik", "3 ukuran teks saja", "jeda 0,3 s sebelum klaim"), (d) daftar sumber, (e) bagian "TIDAK TERVERIFIKASI".

Jangan install apa pun, jangan ubah file lain. Laporkan path + 3 temuan teratas dalam bahasa Indonesia.

### 2026-11-27 16:09 · assistant

I'll start by checking the target directory and then research the primary sources.

### 2026-11-27 16:09 · assistant

Skills loaded: `research`. Now gathering primary sources in parallel.

### 2026-11-27 16:10 · assistant

Search engine returning junk; going direct to known primary URLs.

### 2026-11-27 16:12 · assistant

BBC 9:16 numbers secured. Now Netflix, Material tokens, and academic searches.

### 2026-11-27 16:12 · assistant

Material motion tokens captured (exact ms values). Now Netflix requirements + academic metadata via OpenAlex.

### 2026-11-27 16:19 · assistant

Research done. Writing the single output file now.

### 2026-11-27 16:20 · assistant

Selesai. File: `projects/petarasa/rendang/vo/RESEARCH-craft-shortform.md` (20 KB, 196 baris). Tidak ada file lain yang diubah; tidak ada commit. Skill: `research`.

**3 temuan teratas**

1. **Teks kita di bawah lantai keterbacaan — terukur.** BBC Subtitle Guidelines 9:16 menetapkan font **3,5% tinggi video = 67 px** pada 1920. Kita pakai `.lead` 44 px (2,3%), `.def` 38 px (2,0%), `.kv` 28 px (1,5%). Selain itu safe area 9:16 BBC = **240–1680 px** vertikal: `.label` di `top:160` dan progress bar di `top:1700` sama-sama masuk zona terlarang.

2. **Budget baca kita terlampaui, dan kartu akhir pasti terpotong.** Netflix Indonesia: **42 karakter/baris, 17 CPS** → satu baris penuh = 2,47 s; BBC: **0,3 s/kata**. Kartu akhir kita hanya **2,0 s**, jadi maksimum **34 karakter** terbaca — sementara atribusi `Peta: geoBoundaries (ODbL)` saja 27 karakter + handle + edisi. Beat fakta 5 s juga tidak cukup untuk `lead` + chip + `stat` sekaligus.

3. **Yang terbaca "mesin" adalah ritme seragam, bukan kontennya.** Material menyediakan **16 token 50–1000 ms** + satu kurva `cubic-bezier(0.2,0,0,1)`; memakai satu durasi untuk semua elemen adalah pilihan, bukan standar. Ditambah: cut yang bertepatan dengan **onset gerak** tidak terdeteksi **33%** vs **25%** pada cut biasa (Smith & Henderson 2008) — jadi transisi harus jatuh di tengah gerak, bukan di frame diam. Untuk suara: TTS paling tidak intelligible + paling melelahkan dari 4 jenis tutur, pendengar non-native turun **28–44 poin**, dan intonasi disebut pendengar sebagai pembeda utama manusia vs sintetis.

**Yang jujur belum ada bukti primer** (ditulis di §5): ASL absolut untuk short-form vertikal, ambang "shot statis maksimum sebelum atensi turun", meta-analisis uncanny valley khusus suara, dan studi peer-review tentang ciri visual "AI-generated" — PNAS 2022 justru menunjukkan wajah sintetis sudah tidak terbedakan. "BBC Motion Graphics Guidelines" juga tidak ditemukan sebagai dokumen publik.


## Links

- Back to [[petarasa Index]]
