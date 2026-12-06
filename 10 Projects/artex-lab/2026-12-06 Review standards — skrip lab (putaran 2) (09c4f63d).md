---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A18bb9344-6c8c-45b6-8878-263e93bdadfa%3Adelegate-task%3A09c4f63d-0dcc-4dae-b03a-16a425a0a7b1"
project: "artex-lab"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-06T02:26:39.808Z"
updated: "2026-12-06T02:59:14.803Z"
source: "t3"
generated: true
---

# Review standards — skrip lab (putaran 2)

- Project: [[artex-lab Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-06 02:26 · user

Act as the review sub-agent for this task.

Review STANDARDS (hanya baca; jangan ubah file, jangan jalankan docker, jangan buka .env).

Repo: /home/kelanach/cybersec/artex-lab (BUKAN git repo, jadi tidak ada `git diff` — review isi file saat ini).

File yang berubah/baru di sesi ini:
- scripts/bootstrap.sh, up.sh, status.sh, target.sh, down.sh, verify.sh
- scripts/api-setup.sh, artex-run.sh, backup.sh, prune.sh
- scripts/lib/compose.sh, lib/verify-config.py, lib/env-invariants.py, lib/profile-id.py
- docker-compose.lab.yml, docker-compose.tailnet.yml
- README.md, HANDOFF.md, RUN-2026-12-05.md, RUN-2026-12-06-e2e.md, .gitignore

Standar repo: baca README.md dan HANDOFF.md (aturan keras di sana = standar proyek), plus artex/README.md bagian deployment bila relevan. Standar shell: `set -euo pipefail`, kutip variabel, error eksplisit, idempotent, tanpa secret di argv/log, `shellcheck -x -S warning` bersih (sudah dijalankan via container; jangan mengandalkan ini untuk melewati analisis).

Smell baseline Fowler (repo menang bila bertentangan; semua smell = judgement call; lewati yang sudah ditegakkan tooling):
Mysterious Name · Duplicated Code · Feature Envy · Data Clumps · Primitive Obsession · Repeated Switches · Shotgun Surgery · Divergent Change · Speculative Generality · Message Chains · Middle Man · Refused Bequest. (Definisi standar: nama tidak mengungkap maksud → rename; logika sama di >1 tempat → ekstrak; method lebih banyak akses data objek lain → pindahkan; field/param selalu bersama → bungkus tipe; primitif mewakili konsep domain → beri tipe; switch sama berulang → polimorfisme/map; satu perubahan menyebar banyak file → kumpulkan; satu file banyak alasan berubah → pisah; abstraksi tanpa kebutuhan → hapus; rantai a.b().c().d() → sembunyikan; kelas yang hanya mendelegasikan → hapus; subclass menolak warisan → komposisi.)

Fokus cek keras:
(a) `scripts/down.sh` — apakah reap label-scoped benar-benar tidak bisa menghapus resource proyek lain? Apakah perintahnya idempotent di state kosong?
(b) `scripts/backup.sh` — apakah `rm -rf "${BACKUP_ROOT:?}/$old"` aman (guards), apakah retensi bisa menghapus snapshot terbaru, apakah verifikasi `pg_restore -l` bisa false-positive?
(c) `scripts/prune.sh` — apakah `--apply` bisa menghapus `data/tasks` atau path di luar `/app/data/traffic` + `/app/data/egress-audit`?
(d) `scripts/artex-run.sh` — apakah bisa menyetujui scope non-lab tanpa peringatan (mis. operator/agent memberi IP tailnet)? Apakah loop tunggu bisa menggantung tanpa batas? Apakah menangani timeout/exit code dengan benar?
(e) `scripts/lib/compose.sh` — apakah `die` di dalam subshell (`$(...)`) bisa hilang diam-diam? Apakah `mapfile`/`printf` portabel untuk bash 4?
(f) `docker-compose.lab.yml` — healthcheck/mem_limit/logging apakah bisa menutupi masalah (mis. healthcheck terlalu longgar) atau bertabrakan dengan overlay lain?

Laporkan per file: pelanggaran standar terdokumentasi (kutip aturan + file) vs judgement call vs smell (namai + kutip hunk). Maksimal 400 kata, bahasa Indonesia.

### 2026-12-06 02:26 · assistant

I'll start by reading the project standards and then work through each script.

### 2026-12-06 02:29 · assistant

## Review — ARTEX lab (standar: README.md, HANDOFF.md; smells Fowler)

**(a) down.sh** — layak: state kosong idempoten (`[ "$reaped" -gt 0 ] && echo` tak memicu `set -e`), `--profile target down`, tanpa `-v`. *Judgement*: kepemilikan label bersifat daemon-global, bukan per-lab → instance ARTEX kedua kehilangan `artex.task` container/network-nya. Filter asimetris: container `label=artex.task` saja, network `label=artex.managed_by=artex-runner` (runner sendiri cek keduanya, `sandbox/docker.go:183`). `left=$(docker ps … | wc -l)` tanpa `2>/dev/null`: daemon mati → exit 1 tanpa pesan `FAIL:`.

**(b) backup.sh** — `rm -rf "${BACKUP_ROOT:?}/$old"` aman (basename dari `-printf '%f'`, tak bisa `..`), tapi `[0-9]*` juga mengenai direktori manual berawalan angka. Bug: `--keep 0` (tak divalidasi, beda dgn `--days` di prune.sh) menghapus snapshot yang baru dibuat **lalu tetap** mencetak "Backup ok". `pg_restore -l` hanya baca TOC → klaim komentar "truncated dump fails here" overclaim; `/tmp/verify.dump` tertinggal bila pg_restore gagal. 4× `docker compose exec` melewati `dc` → melanggar header compose.sh "One definition, one error message"; `--verify-only` saat postgres mati → "dump is not readable" (salah diagnosa). Tanpa `umask 077`.

**(c) prune.sh** — di luar cakupan: tidak bisa (`DAYS` digit-only, path literal, `-exec rm -rf {} +` tanpa shell), `data/tasks` aman. Tapi `--apply` **menghapus `traffic/_ca`, `traffic/_index`, `traffic/_blobs`** — terbukti `artex/server/workspace.go:192` dan `ls data/traffic/` (semua store traffic ada di depth 1), jadi "retensi" praktis membunuh CA MITM + index SQLite atau tidak menghapus apa pun. Hunk: `prune_path /app/data/traffic`.

**(d) artex-run.sh** — Bisa: tak ada allowlist; `--target`/`--cidr` bebas (`--cidr 100.124.184.116/32` diterima, `/32` tak dicek) dan scope selalu diposting `"reason": "headless run, target approved by operator"` → melanggar README "Scope hanya host itu… Tailnet IP" + HANDOFF "Jangan mengubah target scope di luar `juice-shop`". Loop terbatas ✓ (`deadline`, `--max-time 120`), tapi `TIMEOUT` tak divalidasi (non-angka → traceback Python). JWT masuk argv curl (kontra header api-setup.sh). `FCOUNT` `len(d)` false-positive; `PORT` dihitung tapi tak dipakai.

**(e) compose.sh** — `die` hilang: `ui_url` memakai `printf … "$(require_env …)"`, exit 1 subshell tidak menggagalkan printf → `UI=$(ui_url)` = `http://:8790`, skrip lanjut (up/status/api-setup/artex-run); verify.sh aman (assignment langsung). `mapfile`/`printf '%s\n' -f` ok untuk bash ≥4.4 (array kosong + `set -u` gagal di <4.4). Duplikasi `-f`: `target.sh:5`, `verify.sh` (2 array) → Shotgun Surgery.

**(f) compose** — `curl` ada di image ✓; healthcheck hanya liveness (tanpa DB/runner, tak ada `depends_on: service_healthy` ke artex) → `healthy` menutupi panel rusak. juice-shop tanpa healthcheck + `restart:"no"` → OOM 768m tampak seperti masalah jaringan. `container_name` global → tabrakan lab kedua. Overlay tak bertabrakan (key terpisah).

**Smell**: Duplicated Code (probe curl+200 ×4; file list ×3; dua `find` di prune → TOCTOU), Message Chains (`$WORK/resp` dibaca 2 langkah), Speculative Generality (`resolve_private_ip` selalu `return 0`), Data Clumps (`/app/data/egress-audit` di 2 skrip); `.gitignore` tanpa `__pycache__/`.

Skills: tidak memuat SKILL.md; review manual terhadap README/HANDOFF.


## Links

- Back to [[artex-lab Index]]
