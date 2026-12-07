---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A6bba6ddf-f68b-4449-a339-c61d0e3c0a8a%3Adelegate-task%3Afcf8403a-6455-4a3b-90fb-f877a6960869"
project: "artex-lab"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-07T16:27:06.578Z"
updated: "2026-12-07T16:41:44.946Z"
source: "t3"
generated: true
---

# Riset goal+prompt+budget ARTEX

- Project: [[artex-lab Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-07 16:27 · user

Act as the research sub-agent for this task.

Riset: bagaimana menulis goal/prompt ARTEX dan menyetel budget agar satu task benar-benar sampai ke finding, bukan habis di eksplorasi. Hanya baca + tulis satu file; jangan jalankan docker, jangan buka .env, jangan ubah apa pun di /home/kelanach/cybersec/artex-lab.

Data kegagalan nyata (pakai sebagai kasus):
- Task 10, target https://boxbox.kelanach.xyz, goal read-only (GET/HEAD saja), budget 1.500.000 token, timeout 1200s. Hasil: 112 request diizinkan, 0 finding, status `timeout`. Log: "[budget] task 10 run budget exhausted, entering the settle sequence" lalu "lifetime spend exceeded hard ceiling, skipping final planner round". Jadi berhenti karena budget, bukan karena goal.
- Task 11, target https://kevelry.kelanach.xyz, goal read-only sama, budget 4.000.000. Hasil: 175 request, **1 finding** (header hardening, severity low) — jadi naik budget mengubah hasil.
- Task 9 (board lokal), read-only, budget 1.5M: 0 finding, 88 request.
- Task 6/7 (juice-shop), read-only-ish, 1.5M: 5-6 finding.

Yang harus kamu cari dari sumber primer di /home/kelanach/cybersec/artex-lab/artex:
1. Struktur goal yang dipakai planner: bagaimana `goal` dipecah (`agent/planner.go`, prompt planner di `agent/prompts` atau DB `agent_prompts`), dan apakah ada panduan resmi soal menulis goal (README bagian task/goal, docs/ARCHITECTURE.md).
2. Anggaran: variabel `ARTEX_TASK_BUDGET_TOKENS`, `ARTEX_TASK_BUDGET_TURNS`, `ARTEX_INTENT_BUDGET_*`; bagaimana `wrap-up reserve` dihitung; estimasi planner/worker per siklus (log menunjukkan "worker estimate 508709 tokens / 17 turns"); floor praktis. Sebut file:baris.
3. Apakah `seed_first_intent` / `target_gate` / `coverage` mempengaruhi kecepatan sampai finding? Sebut file:baris.
4. Apakah ada mekanisme yang membuat planner "menyerah" atau wrap-up lebih awal (mis. `task_brief`, `report_planning_wait`, budget hard ceiling). Sebut file:baris.
5. Apakah prompt read-only (GET/HEAD saja) secara struktural membatasi kelas temuan? Cari di prompt/skill bawaan (`artex/skills/`, `agent/prompts*`) apakah ada daftar teknik yang butuh POST (auth bypass, IDOR via write, stored XSS, mass assignment, CSRF) dan bagaimana ARTEX menyarankan operator menulis batasan.
6. Dari docs resmi: apakah ada rekomendasi eksplisit ukuran budget untuk "real exploration" (README menyebut angka 50.000/70.000 — kutip).

Output: SATU file /home/kelanach/cybersec/research/artex-goal-dan-budget-best-practice-2026-12-07.md. Isi: ringkasan, temuan bertanda file:baris, tabel "gejala -> penyebab -> setelan", dan template goal yang lebih baik (3 varian: read-only, write-allowed pada aset milik sendiri, dan write-allowed dengan batas anti-destruktif). Bahasa Indonesia, maksimal 180 baris. Jangan mengarang angka; kalau tidak ada sumber, tulis "tidak disebutkan di sumber".

### 2026-12-07 16:27 · assistant

I'll start by exploring the source tree to locate the relevant files.

### 2026-12-07 16:41 · assistant

Selesai. Satu file ditulis, tidak ada perubahan lain di `artex-lab`.

**Output:** `/home/kelanach/cybersec/research/artex-goal-dan-budget-best-practice-2026-12-07.md` (178 baris, 54 rujukan `file:baris` unik).

Temuan inti:

1. **Task 10 bukan gagal goal, tapi aritmetika reserve.** Reserve = `max(5%, 20k)` (`agent/budget.go:30-32,79-88`) → 75.000 token untuk 1.5M, sementara satu worker tercatat 508.709 token/17 turn. Hard ceiling = 1.500.000+75.000 (`:185-186`). Urutan dua log itu terjelaskan: `budgetStop` memulai settle (`server/engine_budget.go:56-70`), worker yang masih jalan menagih selama drain 90 s (`engine_timeout.go:22,246-259`), lalu ceiling **dievaluasi ulang** sesudah drain (`:265`) → round planner final dilewati → `timeout`.
2. **Tidak ada panduan tulis goal di README/docs.** Satu-satunya panduan efektif adalah prompt dekomposer (`agent/goals.go:34-46`: goal = final deliverable; recon/teknik/verifikasi dilarang) dan placeholder UI (`overview-tab.tsx:471`).
3. **Fix paling berdampak: `ARTEX_INTENT_BUDGET_TOKENS/_TURNS`**, karena estimasi siklus = rata-rata worker selesai (`budget.go:168-171`) — satu worker rakus memakan seluruh siklus berikutnya. Default konkurensi 3 worker (`server/manager.go:357`) memperparah overshoot.
4. **Read-only membatasi kelas temuan secara struktural**: access-control butuh akun kedua (`skills/api-security/SKILL.md:8`), IDOR two-session (`:56`), mass assignment (`:81`), CSRF (`:40,46`). ARTEX sendiri menulis "non-destructive ≠ read-only" (`agent/worker.go:309`).
5. **Angka resmi** dikutip persis: "below 50,000 … no worker", "50,000-70,000 … one worker then wrap-up", "pick well above 70,000 for real exploration" (`README.md:704-705`, `.env.example:76-78`); minimum multi-siklus **tidak disebutkan di sumber**.
6. Dua konflik setelan yang perlu operator sadari: `method_matrix` wajib untuk klaim coverage (`agent/discovery_gate.go:31`) vs constraint GET/HEAD, dan `target_gate` default ON untuk task ber-scope (`server/server.go:1856`, bertentangan dengan README:285).

Skill: tidak ada SKILL.md yang dimuat (brief membatasi ke riset sumber primer).


## Links

- Back to [[artex-lab Index]]
