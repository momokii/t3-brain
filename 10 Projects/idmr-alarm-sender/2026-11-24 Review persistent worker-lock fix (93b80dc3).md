---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Acf0f6042-a306-41fd-bbcc-c6c776fcb614%3Adelegate-task%3A93b80dc3-b361-4add-bfb1-a88a9ba1f0d2"
project: "idmr-alarm-sender"
status: "completed"
settled: true
settled_at: "2026-11-24T02:00:00.057Z"
provider: "opencode"
created: "2026-11-24T01:58:36.755Z"
updated: "2026-12-01T02:00:54.794Z"
source: "t3"
generated: true
---

# Review persistent worker-lock fix

- Project: [[idmr-alarm-sender Index]]
- Status: `completed`
- Harness: `opencode`

## Transcript

### 2026-11-24 01:58 · user

Act as the review sub-agent for this task.

READ-ONLY focused review, no subagents/edits. Follow repo rules. User requests preproduction assurance of QRadar explicit-send approach. Independent research found real /run RuntimeDirectory deletion/recreation can replace lock inode while foreground manual send retains old FD; systemd concurrent starts/restarts could bypass original configured-only lock. Parent reproduced red by deleting/recreating private runtime dir while lock held, send_offense incorrectly reached source GET. Fix current worker SHA f05e4901ad4ce489185a6c30bc97153b2fa888855de431fe821df76de2fdb18c adds durable_lock_path(db) -> db.name+'.worker.lock' in persistent state dir and acquire_worker_lock(cfg) ExitStack taking durable then configured lock, releasing partial acquisitions; all live entrypoints (main daemon, standalone run_once, send_offense, reconcile/unblock) now use it. Daemon holds locks once per lifetime; loop lock_owned=True unchanged. config_from reserves generated path, load_config forbids config/hardlink aliases. No unit/schema/config key changes. Review just this fix and qradar-to-idmr/tests/test_daemon_isolation.py (7 cases), not earlier extensive dirty visibility/recovery work. Inspect acquisition order, FD release, symlinks/aliases, all entrypoints, /run recreation, production resource impact. Canonical docs/hash updates in progress parent-owned, so report code correctness findings not stale doc hash. You may run synthetic tests but no live/private/systemd operations. Return concrete defects/file-lines or no findings, especially any concurrency bypass remaining under same preserved DB and current-version managed workers. Keep under450 words.

### 2026-11-24 01:59 · assistant

**No actionable findings in the scoped fix.** Reviewed worker SHA256 `f05e4901ad4ce489185a6c30bc97153b2fa888855de431fe821df76de2fdb18c` and the seven isolation tests.

- **Acquisition/release:** `acquire_worker_lock()` consistently acquires the persistent guard before the configured lock. `ExitStack` closes acquired handles in reverse order and releases the persistent guard if configured-lock acquisition fails. Both acquisitions are nonblocking.
- **Entrypoints:** daemon startup, standalone live `run_once`, explicit `send_offense`, and reconcile/unblock acquire the combined guard before ledger operations. The daemon retains both descriptors across polling waits; `lock_owned=True` avoids reacquiring its own locks.
- **Runtime-directory recreation:** unlinking/recreating the configured `/run` lock cannot bypass the still-held persistent guard. I found **no remaining concurrency bypass for current-version managed workers sharing the same preserved, canonical database/state location**.
- **Symlinks/aliases:** configured paths are canonicalized; generated-guard pathname collisions are reserved; existing runtime-file hardlink collisions are rejected by `load_config()`. The derived guard itself is opened with `O_NOFOLLOW`, rejecting a symlink without touching its target.
- **Production impact:** one additional persistent lock file and one additional open descriptor per active live worker; bounded local filesystem/flock work at acquisition. No additional source/destination requests or per-cycle daemon lock acquisition. The existing `StateDirectory` provides the writable persistent location under the unit’s filesystem protections.

**Fresh verification:**  
`PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s qradar-to-idmr/tests -p test_daemon_isolation.py -v`  
**7 tests passed**, including runtime-directory recreation, partial-acquisition cleanup, guard aliases, symlink rejection, and daemon isolation.

Assurance depends on retaining the persistent guard alongside the ledger; manually replacing/unlinking that guard while held, alternate hardlinked database names, or older workers are outside this managed-worker guarantee.

Read-only review completed; no edits, private/live operations, or systemd actions. State records reviewed; parent-owned documentation/hash updates remain with the parent.


## Links

- Back to [[idmr-alarm-sender Index]]
