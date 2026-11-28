---
type: "report"
ticket: "T-0004.pr"
source: "t3-workflow"
generated: true
---

## T-0004 · Add greet() with a unittest

Create greet.py with greet(name) returning 'Hello, <name>!'. Add tests/test_greet.py with two unittest cases: a normal name and an empty string (returns 'Hello, !'). The test command must pass.

- Branch: `ticket/t-0004-add-greet-with-a-unittest`
- Model profile: `fast`
- Thread: `mcp:33273dcf-290d-4dcc-b8ce-4ddf16d383d6`

### Test evidence

```
[PASS] 2026-11-28T03:11:45.211235+00:00
----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

Test command: `python3 -m unittest discover -s tests -q`

## Links

- Project: [[t3-workflow Index]]
