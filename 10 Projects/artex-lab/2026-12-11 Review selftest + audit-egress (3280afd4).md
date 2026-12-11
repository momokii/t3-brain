---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ac6f8f1f1-f7ff-4d9b-980f-aeaa2dcdc393%3Adelegate-task%3A3280afd4-b254-4597-9049-d15a15df924a"
project: "artex-lab"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-11T06:50:06.006Z"
updated: "2026-12-11T07:25:06.510Z"
source: "t3"
generated: true
---

# Review selftest + audit-egress

- Project: [[artex-lab Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-11 06:50 · user

Act as the review sub-agent for this task.

Review kode, hanya baca. Jangan ubah file, jangan jalankan docker, jangan buka .env.

Repo: /home/kelanach/cybersec/artex-lab (git). Review dua artefak baru di commit terakhir:

1. `scripts/selftest.sh` — uji merah-hijau untuk `scripts/readiness.sh`.
2. `scripts/audit-egress.sh` + `scripts/lib/egress-report.py` — ringkasan audit egress.

Konteks yang relevan (sudah diketahui, jangan diusulkan ulang): `db/config.go:189` SaveProfile meng-UPDATE semua kolom, jadi payload profil parsial akan mengosongkan field; `scripts/readiness.sh` memeriksa rate_per_second>0, pool enabled, dan chain>=2.

Fokus, cari yang benar-benar salah:
(a) `selftest.sh`: apakah state **selalu** pulih walau skrip diinterupsi (SIGINT/SIGTERM) atau gagal di tengah? Trap hanya EXIT — apakah cukup? Apakah `set_profile_rps` bisa menghapus field lain saat mengirim balik body dari GET (field apa yang dikirim GET tapi ditolak POST, atau sebaliknya hilang)? Apakah `ORIG_POOL`/`ORIG_RPS` bisa kosong dan membuat restore merusak konfigurasi? Apakah exit code akhir jujur?
(b) `audit-egress.sh`: apakah aman bila direktori audit kosong, bila file JSONL rusak/terpotong, bila task id bukan angka, bila `dc exec` gagal? Apakah `--fail-on-deny` hanya menghitung deny (bukan error)?
(c) `egress-report.py`: parsing header `###`, filter `--since` membandingkan string ISO (apakah format ts JSONL memang ISO 8601 dengan Z sehingga perbandingan leksikografis benar?), sorting task id, dan apakah ada kemungkinan crash pada input aneh.
(d) Apakah ada risiko skrip ini dipanggil saat stack mati dan menghasilkan verdict menyesatkan?

Laporkan per file: temuan + kutip baris + perbaikan minimal. Maksimal 300 kata, bahasa Indonesia. Kalau tidak yakin, tulis "perlu diuji".

### 2026-12-11 06:50 · assistant

I'll review the artifacts read-only.

### 2026-12-11 06:54 · assistant

**`scripts/selftest.sh`**

1. **Exit code tidak jujur** (H). `printf '\n%s ok, %s failed'` + `[ "$FAIL" -eq 0 ]` (161) berjalan **sebelum** `trap 'restore; rm -rf "$WORK"' EXIT` (89); `restore` menelan error (`|| true`, 84/87) dan `bad` di dalamnya menambah FAIL setelah exit code ditetapkan → laporan "N ok, 0 failed", exit 0, config rusak. Fix: `trap 'rc=$?; restore; [ "$FAIL" -eq 0 ] || rc=1; exit $rc' EXIT`.
2. **ORIG_RPS bisa "0"** (H): baris 69 `print(me[0].get("rate_per_second") or 0)` → `"0"` non-kosong, `${ORIG_RPS:-3}` tak pernah jatuh ke 3 → restore menulis 0 → gate merah permanen. Fix: abort sebelum mutasi bila nilai ≤0; verifikasi read-back setelah restore.
3. **ORIG_POOL bisa `"none"`** (M): bila key absen, `{"llm_pool_enabled":none}` = JSON invalid → PUT 400 ditelan → pool tertinggal `false`. Fix: terima hanya `true|false`.
4. **Trap EXIT cukup untuk satu INT/TERM/HUP (terbukti diuji), tapi tidak untuk dua** — Ctrl-C kedua saat restore menghentikannya di tengah (rc=-2, restore tak selesai). Fix: `trap '' INT TERM` di awal `restore`.
5. Roundtrip GET→POST **aman**: `is_default/proxy_set` diabaikan decoder, harga berupa pointer, `proxy` masked di-resolve, `api_key` di-pop → key tersimpan. Tak ada field kosong.

**`scripts/audit-egress.sh`**

1. **Verdict palsu** (H): direktori kosong + `--fail-on-deny` → `no audit entries`, exit 0. `scripts/prune.sh:53` menghapus dir ini → gate hijau tanpa bukti. Fix: exit 1 bila tak ada baris.
2. Task dengan 0 entri hilang diam-diam (`egress-report.py:51 if not entries: continue`) → proxy mati tak terlihat. Fix: cetak baris `NO-LOG` + fail.
3. `dc ps -q` dipanggil dua kali (31); kegagalan docker dilaporkan sebagai "runner not running".

**`scripts/lib/egress-report.py`**

1. **Crash** (H): baris JSONL `null`/`5`/`[1,2]` → `AttributeError` di baris 53. Fix: `if not isinstance(e, dict): continue`.
2. Baris terpotong di-drop diam-diam (34) — bila yang terpotong adalah **deny**, bukti hilang. Fix: hitung error parse, laporkan, gagal di `--fail-on-deny`.
3. `--task 99` (tak ada) + `--fail-on-deny` → exit 0. Fix: gagal bila filter kosong.
4. `--since` leksikografis benar untuk prefix tanggal (`ts` = RFC3339Nano UTC, `policy.go:103`), **tapi** `--since 2026-12-11T07:00:00Z` membuang entri pecahan detik (`.5Z` < `Z`), dan `--since` invalid memfilter semua → "0 denied across N task(s)", exit 0. Fix: normalisasi ke `YYYY-MM-DD`, bandingkan prefix.
5. Sorting: id non-digit → key 0 (tidak crash). `deny_total` hanya `deny`; `error` (dial gagal, `policy.go:304`) diabaikan → run penuh error lolos.

**(d)** Stack mati → `require_ui_ready`/`dc ps` gagal = benar. Satu-satunya jalur green-menyesatkan: audit hilang/di-prune.


## Links

- Back to [[artex-lab Index]]
