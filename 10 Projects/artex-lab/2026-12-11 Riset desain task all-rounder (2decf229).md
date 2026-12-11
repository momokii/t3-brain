---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Adc07a852-8b68-42a6-8c68-d95d200fab2c%3Adelegate-task%3A2decf229-5676-4009-a02d-fd010486f0c9"
project: "artex-lab"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-11T07:27:58.983Z"
updated: "2026-12-11T08:06:47.229Z"
source: "t3"
generated: true
---

# Riset desain task all-rounder

- Project: [[artex-lab Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-11 07:27 · user

Act as the research sub-agent for this task.

Riset: bagaimana menyusun SATU task all-rounder di ARTEX v0.7.1 supaya cakupannya luas tapi tetap produktif (tidak habis di eksplorasi). Hanya baca + tulis satu file. Jangan jalankan docker, jangan buka .env, jangan ubah apa pun di /home/kelanach/cybersec/artex-lab.

Data dari lab ini (pakai sebagai fakta, jangan diulang pengumpulannya):
- Task 24 (goal 7 area, budget 12M, timeout 3000s): 28 temuan, 489 request, berakhir `timeout`, goals 0 met.
- Task 26 (kevelry, 7 area, budget 12M): 1 temuan, 903 request, `timeout`.
- Task 14 (matriks header kecil, 900s): `done` karena goal ditutup fact.
- `workers=6`, `rate_per_second=3`, `run_seconds=3600`, noise profile `quiet`.
- Pool LLM hanya 1 profil (no-op failover).
- `prove_goal` menolak menutup goal dari finding tanpa traffic binding; binding mustahil di sandbox.

Yang harus kamu cari dari sumber primer di /home/kelanach/cybersec/artex-lab/artex dan /home/kelanach/cybersec/research:
1. Dari kode planner (`agent/planner.go`, `agent/goals.go`) dan prompt dekomposer: berapa banyak goal/hipotesis yang wajar dari satu goal panjang sebelum planner mulai mengulang atau menyimpang? Apakah ada batas jumlah goal/intent per task?
2. Dari `server/engine*.go` dan `agent/budget.go`: bagaimana `wrap-up reserve` dan `hard ceiling` dihitung untuk budget besar (mis. 20M)? Berapa sisa efektif sebelum settle?
3. Apakah ada risiko spesifik bila satu task berjalan >1 jam (mis. deadline absolut, drift, memori, transcript tumbuh)? Sebut file:baris.
4. Cara membuat goal all-rounder yang **berhenti**: pola kalimat apa yang membuat planner berhenti menambah hipotesis (rujuk ke prompt/kode, bukan opini).
5. Dari `docs/ARCHITECTURE.md` dan README: apakah disarankan memecah cakupan luas menjadi beberapa task, dan berapa ukuran wajar satu task?

Output: SATU file /home/kelanach/cybersec/research/artex-all-rounder-task-2026-12-11.md. Isi: ringkasan, tabel "keputusan desain goal -> alasan (file:baris)", rekomendasi budget/timeout/workers untuk satu task all-rounder, dan template goal ringkas (maks 12 baris) yang berhenti sendiri. Maksimal 150 baris, bahasa Indonesia, jangan mengarang.

### 2026-12-11 07:28 · assistant

I'll research the ARTEX codebase for these answers.

### 2026-12-11 07:35 · assistant

Now writing the research file.

### 2026-12-11 07:36 · assistant

File: `/home/kelanach/cybersec/research/artex-all-rounder-task-2026-12-11.md` (140 baris, di bawah batas 150).

**Temuan inti (dari kode v0.7.1):**

1. **Tidak ada plafon goal/hipotesis.** Store baca 10.000 goal (`agent/goals.go:236,248`), overview tampil 100 open-first (`db/planner_focus.go:14-18`), hipotesis tak dibatasi. Pembatas nyata bukan jumlah, tapi: (a) tiap goal butuh `prove_goal` sendiri dan task selesai hanya saat goal terakhir tertutup (`agent/planner.go:489`), (b) finding **tidak** bisa menutup goal tanpa `traffic_ref` terikat (`agent/tools.go:1614,1720-1728`), sedangkan fact `source=tool_output`+`confidence=observed`+evidence verbatim **bisa** (`agent/tools.go:1660-1698,2039`; `db/exploration.go:1865-1901`) — jalur task 14. Wajar: 3–4 goal sejenis bukti, 2–3 rute (`agent/planner.go:507`), maks 4 intent/round (`:519`).

2. **Budget 20M:** reserve `max(5%, 20k)` = 1.000.000 token (`agent/budget.go:30-32,79-88`). Dispatch berhenti saat `remaining ≤ reserve` ⇒ spent 19M; hard ceiling 21M (`:185-186`), di titik itu provider menolak dan settle **melewati** round goal terakhir → `timeout` (`server/engine_timeout.go:265-267`). Overshoot saat drain 90s (`:22,246-259`) harus < reserve ⇒ `workers × cap intent < 5% budget`; dengan 6 worker di 20M cap ≤ ~150k/run, di 12M ≤ ~95k/run. Karena itu turunkan worker, jangan potong cap.

3. **Risiko >1 jam:** deadline absolut dari `first_run` (`db/tasks.go:48`), worker dipotong `min(run_seconds, sisa deadline)` (`agent/taskclock.go:104-119`), drain 90s lalu hard-cancel (fakta yang belum ditulis hilang), planner heartbeat floor 600s + quiet-mode, planner tanpa wall-clock sendiri (`agent/planner.go:655-658`), retry provider 30s/5m/30m lalu `needs_attention` (`db/planner_progress.go:136,140`), transcript mengakumulasi per task (`agent/planner.go:713`).

4. **Pola yang membuat planner berhenti:** goal dengan batas terukur (dicek paksa sebelum `prove_goal`, `:492`), tutup hipotesis dengan `close_reason` (varian ditolak tanpa `new_evidence`, `agent/hypothesis.go:41-50`; `agent/planner.go:180`), satu re-examination per arah negatif (`:486`), larangan retry arah `done` (`:500-503`), dan larangan menambah goal/host dari data (`:198`).

5. **README/docs tidak menyarankan memecah task** dan tidak memberi ukuran wajar; yang ada hanya lantai budget (`README.md:704-705`).

Rekomendasi: 15–20M token, intent 200–250k/12–15 turn, **workers 2–3** (quiet = 1 request in-flight per host, `egress/egress.go:56`), timeout 3600s, `run_seconds` 900–1200, `coverage_enabled=false`, plus template goal 10 baris di §5.

Skill: tidak ada yang dimuat — pekerjaan ini read-only riset kode dengan satu file keluaran.


## Links

- Back to [[artex-lab Index]]
