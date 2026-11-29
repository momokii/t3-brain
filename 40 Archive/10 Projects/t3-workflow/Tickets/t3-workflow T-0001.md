---
type: "ticket"
ticket: "T-0001"
status: "done"
priority: 2
project: "t3-workflow"
profile: "fast"
thread_id: "mcp:72b322c1-fc37-4640-9e92-c75484955db9"
updated: "2026-11-28T07:20:43.178335+00:00"
source: "t3-workflow"
generated: true
deleted_in_source: true
archived_at: "2026-11-29T06:15:12Z"
---

# T-0001 · Pilot: buktikan loop tiket → thread → status

- Project: [[t3-workflow Index]]
- Thread: [[2026-11-25 Main t3-workflow (72b322c1)]]
- Status: `done` · priority `2`
- Report: [[Report t3-workflow T-0001]]

## Test command

```bash
python3 -m unittest discover -s tests
```

## Context

Tiket pilot untuk menguji watcher fase 4. Jangan menulis kode produksi; cukup laporkan rencana dan hasil test.

## Proof

```
[LULUS] 2026-11-25T15:48:03.743876+00:00
127.0.0.1 - "POST /api/approvals/1/decide HTTP/1.1" 401 -
.127.0.0.1 - "POST /api/approvals/1/decide HTTP/1.1" 200 -
127.0.0.1 - "POST /api/approvals/1/decide HTTP/1.1" 409 -
.127.0.0.1 - "POST /api/tickets/T-0002/move HTTP/1.1" 200 -
.127.0.0.1 - "GET /api/tickets HTTP/1.1" 200 -
.127.0.0.1 - "POST /api/tickets/T-0001/move HTTP/1.1" 200 -
.127.0.0.1 - "POST /api/tickets/T-0001/move HTTP/1.1" 401 -
.127.0.0.1 - "POST /api/tickets/T-0002/move HTTP/1.1" 409 -
.127.0.0.1 - "GET / HTTP/1.1" 200 -
.127.0.0.1 - "GET /api/report/T-0001 HTTP/1.1" 200 -
.127.0.0.1 - "GET /api/report/T-9999 HTTP/1.1" 404 -
.127.0.0.1 - "GET /api/tickets HTTP/1.1" 200 -
........................
----------------------------------------------------------------------
Ran 34 tests in 3.283s

OK
```

## Note

kembali ke done setelah uji container
