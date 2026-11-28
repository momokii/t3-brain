---
type: "report"
ticket: "T-0005"
source: "t3-workflow"
generated: true
---

# T-0005 · Add .gitignore for Python bytecode

- **Status**: `done`
- **Project**: e2e-loop-1795834852
- **Model profile**: fast
- **Priority**: 2
- **Created**: 2026-11-28T03:56:19.099710+00:00
- **Updated**: 2026-11-28T04:03:37.625947+00:00
- **Thread**: `mcp:37907915-3b90-4c17-ba3c-84e3a3e48df7`

## Test command

```bash
python3 -m unittest discover -s tests -q
```

## Description

Add a .gitignore at the repository root that ignores __pycache__/ and *.pyc. The unit tests must keep passing.

## Evidence and notes

release: pushed ticket/t-0005-add-gitignore-for-python-bytecode to origin

### Test evidence

```
[PASS] 2026-11-28T03:59:33.982454+00:00
----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

## Independent review

- **Verdict**: `ACCEPT`
- **Reviewer**: pi / opencode-go/deepseek-v4.1-flash
- **Review thread**: `mcp:bc9b9e31-ec9d-4b22-a424-d2804f27be16`
- **Attempt**: 1
- **Started**: 2026-11-28T04:01:35.061540+00:00
- **Finished**: 2026-11-28T04:03:37.489932+00:00

### Findings

**Verdict review — T-0005**
Correct and sufficient for the ticket:
- `.gitignore:1-2` — exactly the two required patterns, at the repo root, LF-terminated, no BOM, no unrelated entries.
- Patterns verified effective: `git check-ignore -v` matches both root-level (`__pycache__/greet.cpython-311.pyc`) and nested (`tests/__pycache__/test_greet.cpython-311.pyc`) bytecode against `.gitignore:1`, so `__pycache__/` catches all depths and `*.pyc` covers loose bytecode files.
- Tests independently re-run: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q` → `Ran 2 tests ... OK`, exit 0. Matches the recorded host PASS.
- Working tree is clean apart from the intended new file (`?? .gitignore`), consistent with an empty `git diff HEAD`.
One non-blocking note (pre-existing, outside this ticket's deliverable):
- `__pycache__/greet.cpython-312.pyc` and `tests/__pycache__/test_greet.cpython-312.pyc` are still **tracked** in HEAD (commit `12113a6`). `.gitignore` never untracks already-indexed files, so those two blobs will continue to be committed and can still churn. Truly stopping bytecode in the repo needs a follow-up `git rm --cached` (or `git rm -r --cached __pycache__ tests/__pycache__`) commit. The ticket only asked for the ignore file, so this does not fail the change — but flag it so the intent isn't assumed complete.

## History

| Time | Event | Detail |
|---|---|---|
| 2026-11-28T03:56:19 | created | status=backlog profile=fast |
| 2026-11-28T03:56:19 | edited | priority, title |
| 2026-11-28T03:56:19 | moved | backlog → ready |
| 2026-11-28T03:57:32 | claimed | watcher |
| 2026-11-28T03:57:33 | thread | mcp:37907915-3b90-4c17-ba3c-84e3a3e48df7 |
| 2026-11-28T03:59:33 | moved | in-progress → testing thread finished (completed) |
| 2026-11-28T03:59:33 | proof | pass |
| 2026-11-28T03:59:33 | moved | testing → review test passed |
| 2026-11-28T04:01:35 | verify-started | attempt 1 · pi/opencode-go/deepseek-v4.1-flash · run run:thread:mcp%3Abc9b9e31-ec9d-4b22-a424-d2804f27be16:ordinal:1 |
| 2026-11-28T04:03:37 | verify-accept | **Verdict review — T-0005**
Correct and sufficient for the ticket:
- `.gitignore:1-2` — exactly the two required patterns, at the repo root, LF-terminated, no BOM, no unrelated entries.
- Patterns ver |
| 2026-11-28T04:03:37 | pr-body | /home/kelanach/.local/state/t3-workflow/reports/T-0005.pr.md |
| 2026-11-28T04:03:37 | branch | ticket/t-0005-add-gitignore-for-python-bytecode |
| 2026-11-28T04:03:37 | moved | review → done release: pushed ticket/t-0005-add-gitignore-for-python-bytecode to origin |
| 2026-11-28T04:03:37 | report | /home/kelanach/.local/state/t3-workflow/reports/T-0005.md |

## Links

- Project: [[t3-workflow Index]]
