---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A6f4bd00b-3148-43d1-abc9-ed72bf5b56cc%3Adelegate-task%3A2c7b3293-29a0-4e00-9b5b-5952be934401"
project: "t3-workflow"
status: "running"
settled: false
provider: "pi"
created: "2026-12-02T01:10:57.445Z"
updated: "2026-12-02T01:15:32.369Z"
source: "t3"
generated: true
---

# Final-review fix wave

- Project: [[t3-workflow Index]]
- Status: `running`
- Harness: `pi`

## Transcript

### 2026-12-02 01:10 · user

Act as the implementation sub-agent for this task.

Final-review fix wave for the t3-workflow hardening branch. Read the plan and ledger:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/docs/production-readiness-implementation-plan.md
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/progress.md

Work from: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening
Branch: hardening/production-readiness. Python 3.12 stdlib only; no new deps; tests hermetic; `make check` green; conventional commits; no history/force-push. Do not spawn subagents.

Apply ALL of these findings from the final whole-branch review, with tests:

1. Important — `docs/operations.md:136-140` restore destroys post-snapshot evidence. The DB is moved to `.before-restore`, but reports/attachments are `rm -rf`'d and audit overwritten. Change the documented restore to move **all four** current pieces to `.before-restore` names/directories before copying the snapshot; never silently delete evidence. Keep the verification steps. This is docs-only, but the runbook must be internally consistent.

2. Important — `--reports ""` / `--attachments ""` / `--audit ""` on `tickets/cli.py backup` still becomes `Path(".")` and can snapshot the CWD. Reject blank explicit source flags with a clear non-zero CLI error (or route through a blank-rejecting helper); do not fall back to a surprising directory. Add a focused test proving a blank explicit flag fails and does not create a snapshot.

3. Important — `POST /healthz` at `board/server.py:1169-1176` returns the old pre-branch payload. Extract one health payload builder and use it for GET and POST, or delete the POST branch if it is truly dead; add a test that POST and GET have the same keys/values. Do not expose paths.

4. Minor — `board/server.py:326` `int(data.get("interval"))` is outside the try; malformed `watcher.json` 500s health/metrics. Move it inside the guarded parse; add test with malformed interval.

5. Minor docs — `docs/operations.md:106-110` advertises `T3_AUDIT_PATH`, but the bridge hardcodes `~/.local/state/t3-bridge/audit.jsonl`; clarify that `T3_AUDIT_PATH` is a backup-source override, not a bridge setting.

6. Minor docs — add a one-line "Superseded" note to `docs/security-hardening-plan.md` where it says to keep style `unsafe-inline`; Task 6 removed it.

Do not change the report/backup semantics beyond these. Run the focused tests and `make check`; commit the code and docs (one or two logical commits). Append a fix report to `docs/production-readiness-implementation-plan`? No — write the report to:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/production-readiness-implementation-plan/final-fix-report.md

Report back ONLY: status, commits, one-line test summary, concerns, report path.

### 2026-12-02 01:11 · assistant

I'll start by reading the plan, ledger, and the specific code/docs locations.

### 2026-12-02 01:12 · assistant

Now applying the code fixes.


## Links

- Back to [[t3-workflow Index]]
