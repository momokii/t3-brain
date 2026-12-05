---
type: "ticket"
ticket: "T-0002"
status: "done"
priority: 2
project: "boxbox-replay"
provider: "pi"
model: "opencode-go/deepseek-v4.1-flash"
thread_id: "mcp:9355b3f8-5d16-45ff-b724-a307ae670ce8"
branch: "ticket/t-0002-v5-features-research"
pr_url: "https://github.com/momokii/boxbox-replay/compare/main...ticket/t-0002-v5-features-research?expand=1"
updated: "2026-12-05T06:24:10.774084+00:00"
source: "t3-workflow"
generated: true
---

# T-0002 · [v5] Features Research

- Project: [[boxbox-replay Index]]
- Thread: [[2026-12-05 T-0002 · v5 Features Research (9355b3f8)]]
- Status: `done` · priority `2`
- Report: [[Report boxbox-replay T-0002]]

## Test command

```bash
./scripts/test.sh
```

## Context

Terkait fitur dan versi yang sudah berjalan sekarang kan ada di versi 4 ya. Nah saya ingin kamu coba mencari dengan melakukan e2e pengecekan juga secara menyeluruh pertama terkait setup yang ada dan kemunggkinan jika ada temuan atau perbaikan ditemukan gitu ya. Properly cari disegala sisi, selayaknya kamu seorang Cybersec Pentester dan segala hal-nya ya. 
Kemudian, selain hal itu kamu juga bisa menjadi diinternet terkait kemungkinan  untuk fitur MAJOR BARU yang dapat diimplementasiklan, pastikan terkait fitur baru itu HARUS SEBESAR itu hingga kita bisa menyebutnya setelah ini adalah merupakan v5, cari dari berbagai sumber namun pastikan merupakan sumber valid dan buka scam termasuk kamu harus berikan data yang valid dan bukan halusinasi gitu ya
no rush no mistakes. Pastikan lakukan dengan proper dan e2e

## Proof

```
[PASS] 2026-12-05T06:16:03.425800+00:00
........................................................................ [ 62%]
............................................                             [100%]
=============================== warnings summary ===============================
.venv/lib/python3.12/site-packages/fastapi/testclient.py:1
  /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/boxbox-replay/.venv/lib/python3.12/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
116 passed, 1 warning in 1.60s

[1m[30m[46m RUN [49m[39m[22m [36mv5.0.5 [39m[90m/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/boxbox-replay/web[39m

 [32m✓[39m src/session.test.ts [2m([22m[2m8 tests[22m[2m)[22m[32m 8[2mms[22m[39m
 [32m✓[39m src/game.test.ts [2m([22m[2m22 tests[22m[2m)[22m[32m 33[2mms[22m[39m
 [32m✓[39m src/gameShareCard.test.ts [2m([22m[2m3 tests[22m[2m)[22m[32m 9[2mms[22m[39m
 [32m✓[39m src/track3d.test.ts [2m([22m[2m5 tests[22m[2m)[22m[32m 12[2mms[22m[39m
 [32m✓[39m src/duel.test.ts [2m([22m[2m7 tests[22m[2m)[22m[32m 11[2mms[22m[39m
 [32m✓[39m src/retirements.test.ts [2m([22m[2m5 tests[22m[2m)[22m[32m 7[2mms[22m[39m
 [32m✓[39m src/segments.test.ts [2m([22m[2m4 tests[22m[2m)[22m[32m 9[2mms[22m[39m
 [32m✓[39m src/throttle.test.ts [2m([22m[2m4 tests[22m[2m)[22m[32m 16[2mms[22m[39m
 [32m✓[39m src/sort.test.ts [2m([22m[2m3 tests[22m[2m)[22m[32m 25[2mms[22m[39m
 [32m✓[39m src/recents.test.ts [2m([22m[2m5 tests[22m[2m)[22m[32m 11[2mms[22m[39m
 [32m✓[39m src/playback.test.ts [2m([22m[2m5 tests[22m[2m)[22m[32m 27[2mms[22m[39m
 [32m✓[39m src/chatStore.test.ts [2m([22m[2m4 tests[22m[2m)[22m[32m 11[2mms[22m[39m
 [32m✓[39m src/perf.test.ts [2m([22m[2m4 tests[22m[2m)[22m[32m 14[2mms[22m[39m
 [32m✓[39m src/battles.test.ts [2m([22m[2m3 tests[22m[2m)[22m[32m 9[2mms[22m[39m
 [32m✓[39m src/windows.test.ts [2m([22m[2m5 tests[22m[2m)[22m[32m 7[2mms[22m[39m
 [32m✓[39m src/pitstats.test.ts [2m([22m[2m3 tests[22m[2m)[22m[32m 8[2mms[22m[39m
 [32m✓[39m src/shareCard.test.ts [2m([22m[2m4 tests[22m[2m)[22m[32m 7[2mms[22m[39m
 [32m✓[39m src/format.test.ts [2m([22m[2m3 tests[22m[2m)[22m[32m 8[2mms[22m[39m
 [32m✓[39m src/sectors.test.ts [2m([22m[2m2 tests[22m[2m)[22m[32m 6[2mms[22m[39m
 [32m✓[39m src/offline.test.ts [2m([22m[2m2 tests[22m[2m)[22m[32m 7[2mms[22m[39m
 [32m✓[39m src/pitlane.test.ts [2m([22m[2m3 tests[22m[2m)[22m[32m 7[2mms[22m[39m
 [32m✓[39m src/inputs.test.ts [2m([22m[2m2 tests[22m[2m)[22m[32m 6[2mms[22m[39m
 [32m✓[39m src/export.test.ts [2m([22m[2m3 tests[22m[2m)[22m[32m 4[2mms[22m[39m

[2m Test Files [22m [1m[32m23 passed[39m[22m[90m (23)[39m
[2m      Tests [22m [1m[32m109 passed[39m[22m[90m (109)[39m
[2m   Start at [22m 13:16:02
[2m   Duration [22m 892ms[2m (transform 69%, import 18%, tests 8%, worker 5%)[22m
```

## Note

release: pushed ticket/t-0002-v5-features-research to origin
