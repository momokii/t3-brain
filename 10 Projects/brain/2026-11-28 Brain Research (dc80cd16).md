---
type: "thread"
thread_id: "mcp:dc80cd16-bca0-4965-a56b-8df2b39eab2e"
project: "brain"
status: "completed"
settled: true
provider: "pi"
created: "2026-11-28T08:59:12.980Z"
updated: "2026-11-28T09:52:56.758Z"
source: "t3"
generated: true
---

# Brain Research

- Project: [[brain Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 08:59 · user

Brain Research

research the now setup of this repo, you can do like research from internet and check if the now repo was good enough or need some improvement, and at the end if need improve, improve it based on the best practices method ya

Test command that must pass:
make check

Ticket: T-0003 · project: brain
Finish this ticket and report the result. The watcher owns the ticket status; you do not need to move it.

### 2026-11-28 08:59 · assistant

I'll start by understanding the repo setup, then research best practices.

### 2026-11-28 09:02 · assistant

Baseline is green. Now implementing the improvements I found, starting with the checker.

### 2026-11-28 09:04 · assistant

Now adding regression tests for each fix.

### 2026-11-28 09:06 · assistant

The watcher just exposed a real gap: archives and `Home.md` are generated but never committed. Fixing that too.

### 2026-11-28 09:09 · assistant

Live run caught another real bug: a timed-out `git push` crashes the unit instead of retrying. Fixing.

### 2026-11-28 09:13 · assistant

Now updating the documentation to match the improved behaviour.

### 2026-11-28 09:22 · assistant

Selesai. Ringkasan hasil audit + perbaikan untuk **T-0003**.

## Verdict

Setup-nya sudah kuat (7 ronde review sebelumnya), tapi ada **14 titik di mana sistemnya diam-diam tidak sesuai dengan sumber primer** — 8 di antaranya kelas *hard*: bisa memblokir commit otomatis, menghilangkan arsip, atau bikin unit crash. Semua sudah diperbaiki + ada regression test.

## Temuan hard (dengan bukti)

| # | Temuan | Bukti |
|---|---|---|
| 1 | Checker menganggap `[[Note.md]]` & `[[Folder/Note]]` sebagai "tautan rusak", padahal itu bentuk resmi Obsidian (`Internal links`: `[[Three laws of motion]]` ≡ `[[Three laws of motion.md]]`). Karena watcher menggating commit pada checker → **satu catatan manual valid bisa memblokir semua sync** | reproduksi: `check_vault` → `1 error` pada vault uji |
| 2 | `40 Archive/` dan `Home.md` dihasilkan exporter tapi tidak pernah di-stage → arsip tidak pernah masuk git; clone baru kehilangan arsip | live: `?? 40 Archive/.../Report t3-workflow T-0003.md` menggantung untracked |
| 3 | `git push` punya timeout 120 s tanpa handler `TimeoutExpired` → remote tidak terjangkau = **traceback, retry 3× tidak pernah jalan** | live di jurnal 16:09 (`subprocess.TimeoutExpired`) |
| 4 | `Persistent=true` dipasang pada timer tanpa `OnCalendar=` — `systemd.timer(5)`: "only has an effect on timers configured with `OnCalendar=`". Klaim README "catch up after suspend" **salah** | `man systemd.timer` |
| 5 | Scan rahasia hanya di 5 folder konten → token di `Home.md`/root note lolos dari gate yang mengklaim menolak secret | — |
| 6 | `Status.md` menaut tiket basi sebagai `[[T-0001]]`, padahal nama catatannya `<project> T-0001` → tautan rusak → commit terblokir | — |
| 7 | `watch.commit()` dianotasi `-> str` tapi mengembalikan tuple; satu cabang `return` string tunggal → `ok, message = commit(...)` = `ValueError` | — |
| 8 | Payload `Service` tidak ada timeout: satu run macet memblokir semua run berikutnya | — |

Ditambah: `sync_t3` membocorkan koneksi sqlite di jalur "manifest tidak berubah", `brain get index` bisa resolve ke `<project> Index` (suffix rule terlalu longgar), `bin/brain` crash kalau `~/brain` symlink, `t3_activity`/`ticket_activity` mati total saat DB terkunci, `90 Meta/Conventions.md` masih menulis nama tiket lama.

## Yang ditambahkan (best practice)

- **`systemd/`** di repo + `make install-units`; timer jadi `OnCalendar=*:0/15` (Persistent benar-benar berlaku), `TimeoutStartSec=15min`, `GIT_TERMINAL_PROMPT=0`.
- **`.gitattributes`** `eol=lf` + binary — clone di tablet/Windows tidak jadi whole-file diff.
- **`.github/workflows/ci.yml`** → `make lint/test/check` tiap push.
- **Makefile**: target `lint` (pakai `py_compile`, sudah diuji negatif: syntax error di `bin/brain` benar-benar ditangkap), `restore-check` masuk `.PHONY` + exit 2 kalau tanpa remote, `export` tidak lagi membawa `.brain.lock`/`__pycache__`, `install-units`.
- Dokumen disinkronkan: `README.md`, `AGENTS.md` (invariant 14–16), `RESEARCH.md` (audit + decision 26–34), `REVIEW.md` (Round 7), `docs/contract.md`, `90 Meta/Conventions.md`.

## Verifikasi

```
make lint   → ok (negative control: syntax error tertangkap)
make test   → Ran 52 tests ... OK   (dari 43, 9 test baru)
make check  → 355 catatan · 0 error · 0 peringatan   ← test command tiket: LULUS
make export / make restore-check → clean
copy repo tanpa DB T3 (jalur CI) → lint+test+check hijau
live: timer reinstall → OnCalendar=*:00/15, archived note ter-commit,
      push timeout kini: "git: commit dibuat, push gagal setelah 3 percobaan:
      git push melebihi 120 detik" (exit 1, OnFailure alert — tanpa traceback)
```

## Dua catatan

1. **Perubahan kode belum saya commit** (belum ada instruksi commit): 15 file termodifikasi + `.gitattributes`, `.github/`, `systemd/` masih untracked. Bilang saja kalau mau saya commit.
2. **Jaringan ke `github.com:443` sedang mati** (DNS resolve, TCP timeout; `raw.githubusercontent.com` normal). Repo lokal **3 commit di depan remote**; timer akan gagal bersih 

… (dipotong, 4257 karakter)


## Links

- Back to [[brain Index]]
- Ticket: [[brain T-0003]] — `done` · Brain Research
