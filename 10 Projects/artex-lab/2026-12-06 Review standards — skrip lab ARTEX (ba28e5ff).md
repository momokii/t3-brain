---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A18bb9344-6c8c-45b6-8878-263e93bdadfa%3Adelegate-task%3Aba28e5ff-87e5-4ee0-82e9-4eb8c50a4a24"
project: "artex-lab"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-06T01:01:03.148Z"
updated: "2026-12-06T01:32:30.292Z"
source: "t3"
generated: true
---

# Review standards — skrip lab ARTEX

- Project: [[artex-lab Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-06 01:01 · user

Act as the review sub-agent for this task.

Code review — axis STANDARDS, hanya baca. Jangan mengubah file apa pun, jangan jalankan docker, jangan sentuh .env.

Konteks: direktori /home/kelanach/cybersec/artex-lab BUKAN git repo, jadi `git diff` tidak mungkin. Review dilakukan atas isi file saat ini, fokus pada file yang diubah di sesi ini:
- docker-compose.tailnet.yml (baru)
- scripts/up.sh, scripts/status.sh, scripts/down.sh, scripts/verify.sh (diubah)
- README.md (3 suntingan)
- RUN-2026-12-05.md (baru)
- /tmp/artex-setup.sh (skrip setup API di luar repo — nilai apakah seharusnya dipindah ke scripts/)

Sumber standar yang ada di repo: baca /home/kelanach/cybersec/artex-lab/README.md dan HANDOFF.md (aturan keras di sana adalah standar proyek), plus artex/README.md bagian deployment kalau relevan. Standar shell: `set -euo pipefail`, kutip variabel, jangan echo secret, idempotent, `bash -n` bersih.

Selain standar repo, pakai smell baseline Fowler ini (repo menang kalau bertentangan; semua smell = judgement call, bukan pelanggaran keras; lewati apa pun yang sudah ditegakkan tooling):
- Mysterious Name — nama fungsi/variabel/tipe tidak mengungkap maksud. → rename.
- Duplicated Code — bentuk logika sama muncul di lebih dari satu hunk/file. → ekstrak, panggil dari keduanya.
- Feature Envy — method lebih banyak mengakses data objek lain daripada miliknya. → pindahkan.
- Data Clumps — beberapa field/param selalu muncul bersama. → bungkus jadi satu tipe.
- Primitive Obsession — primitif/string mewakili konsep domain. → beri tipe kecil.
- Repeated Switches — switch/if-cascade pada tipe yang sama berulang. → polimorfisme atau satu map bersama.
- Shotgun Surgery — satu perubahan logis memaksa suntingan tersebar di banyak file. → kumpulkan yang berubah bersama.
- Divergent Change — satu file disunting untuk beberapa alasan tak berhubungan. → pisah.
- Speculative Generality — abstraksi/param/hook untuk kebutuhan yang tidak diminta spec. → hapus.
- Message Chains — navigasi a.b().c().d() panjang. → sembunyikan di satu method.
- Middle Man — kelas/fungsi yang hanya mendelegasikan. → panggil target langsung.
- Refused Bequest — subclass mengabaikan/menimpa sebagian besar warisannya. → komposisi.

Laporkan, per file/hunk: (a) setiap tempat yang melanggar standar terdokumentasi — sebut standarnya (file + aturan); (b) smell baseline yang terlihat — namai dan kutip hunk-nya. Pisahkan pelanggaran keras dari judgement call. Cek khusus: apakah `docker-compose.tailnet.yml` + `!override` benar-benar menjaga invarian (8788 loopback, juice-shop tanpa port host, tidak ada 0.0.0.0); apakah `down.sh` yang baru idempotent dan tidak bisa menghapus data/volume; apakah ada secret yang bisa tercetak ke stdout/log; apakah ada race/path salah. Maksimal 400 kata. Bahasa Indonesia.

### 2026-12-06 01:01 · assistant

I'll start by exploring the repo structure and reading the key files.

### 2026-12-06 01:02 · assistant

## Hard violation (standar repo)

**H1 — HANDOFF.md dilanggar, bukan diperbarui.** Aturan keras: "Jangan bind UI ke `0.0.0.0` atau Tailnet"; DoD: "UI hidup di `127.0.0.1:8787`". README.md:4 "Bukan untuk … Tailnet". Overlay ditambah tanpa menyunting HANDOFF → dokumen acuan sekarang bertentangan dengan kode.

**H2 — Invarian `0.0.0.0` tidak dijaga.** `docker-compose.tailnet.yml:18` hanya `:?non-empty`. `verify.sh:20` menegaskan `host_ip == $TIP`, dan `TIP` diambil dari `.env` → `ARTEX_TAILNET_IP=0.0.0.0` **lolos dengan status hijau**. README:7 klaim "tidak ada bind ke 0.0.0.0" tidak diverifikasi.

**H3 — `!override` tidak dibuktikan.** `verify.sh` cek 8788-loopback, tapi tak pernah menegaskan `127.0.0.1:8787` **hilang**. Bila tag diabaikan Compose <2.24.4, base list di-append dan verify tetap PASS.

**H4 — Secret di argv + `/tmp`.** `/tmp/artex-setup.sh`: `curl -d "$BODY"` (password admin) dan `-d "$PROFILE"` (api_key) → terbaca `ps`; `-o /tmp/init.out|login.out|prof.out|test.out` path tetap 0644 (JWT, kemungkinan api_key) padahal `JAR` sudah pakai `mktemp` — pola sama, satu benar satu tidak.

**H5 — `.gitignore` bolong.** `.lab-jwt`, `.lab-admin-password` (600, di root lab) tidak di-ignore; `git init` → commit secret.

**H6 — `down.sh:15-22` melebar keluar lab.** `artex.task` + regex `^(artex-task-|egress-net$)` bersifat daemon-wide: `docker network rm egress-net` milik proyek lain ikut terhapus. Filter seharusnya `label=com.docker.compose.project`. Prefix `artex-task-` di-hardcode padahal runner membaca `ARTEX_TASK_NET_PREFIX` → orphan bila diubah.

**H7 — Doc gap + gagal senyap.** README:27 menyuruh `ARTEX_TAILNET=1 ./scripts/up.sh` tanpa menyebut `ARTEX_TAILNET_IP/_PORT` harus ada di `.env`. Bila baris itu absen, `up.sh:16`/`status.sh:8` mati `exit=1` **tanpa pesan** (saya reproduksi) sebelum compose sempat memberi error `:?`.

## Judgement call
Setup token dicetak ke stdout (`up.sh:20`, `status.sh:12`) — sesuai README, tapi kini menjangkau control plane via tailnet. `verify.sh` bergantung format output Compose (`-A3`, `published: "8788"`, `sed '/^  juice-shop:/'`). `stat -c` Linux-only. `/tmp/artex-setup.sh` hardcode `$HOME/cybersec` + `artex-artex-1`.

## Smell (Fowler)
- **Duplicated Code** — blok `FILES=(...)`/`UI=` identik di `up.sh:14`, `status.sh:5`, `down.sh:5`, `verify.sh:13`; grep `.env` sama di 3 skrip + `/tmp`. Ekstrak `scripts/lib/compose.sh`.
- **Shotgun Surgery** — pin `6479ed70…` di `bootstrap.sh:6`, `verify.sh:5`, HANDOFF, README; default port 8790 di compose `:-8790` vs skrip yang mewajibkan `.env` (Dua sumber kebenaran).
- **Feature Envy** — `down.sh` mengintip inventaris daemon, bukan resource milik proyek.
- **Data Clumps / Primitive Obsession** — `TIP`+`TPORT`+`UI` selalu bersama sebagai string mentah; 8787/8788/8790 literal di 5 file.
- **Mysterious Name** — `FILES`, `TIP`, `TPORT`, `OUT`.

**Jawaban cek khusus:** 8788-loopback ✅, juice-shop tanpa host port ✅, `down.sh` tanpa `-v` → volume/data aman ✅ + idempotent ✅, tapi blast radius H6 ❌. `bash -n` bersih untuk 7 skrip.

Tidak ada file diubah; docker tidak dijalankan.


## Links

- Back to [[artex-lab Index]]
