---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A0a3875f3-b7d8-4b2a-a2ab-20acd7db9556%3Adelegate-task%3Ae5b831ad-7722-48b5-ad61-48f64653d54d"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-11-28T07:20:07.863Z"
provider: "pi"
created: "2026-11-28T07:18:17.470Z"
updated: "2026-12-05T07:20:17.920Z"
source: "t3"
generated: true
---

# Review: spec for the HTML report and attempt badge

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-11-28 07:18 · user

Act as the review sub-agent for this task.

Spec review of /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow.

Fixed point: f357ca4. Diff: `git diff f357ca4...HEAD`. Commits: `git log f357ca4..HEAD --oneline` (25b85cf).

Read-only. Do not edit, commit or push. Report in chat only.

Spec, verbatim from the owner:
1. "iyaa yang B C bisa" where B was: tidy the three judgement calls from the earlier review — (i) fold the folder picker's three module-level mutables into one state object, (ii) remove or test the hand-written markdown renderer, (iii) make the folder-picker test independent of `Path.home()`; C was the optional additions: browser test in CI (needs `sudo t3 browser setup`, AppArmor), PDF report, or delete-ticket-with-thread (only project-wide deletion exists).
2. "saya sebelumnya tuh liat dari testing kamu sebelumnya, nah itu tiket sudah di 'Done' tapi kenapa reviewnya tuh '1/2' gitu, kenapa ga semua, coba cek secara proper" — i.e. check why a done ticket showed review `1/2` instead of a complete count, and fix the presentation if it is misleading.

Relevant files: tickets/store.py (report_html, write_report), board/server.py (report?format=html), board/static/index.html (badge, report dialog), bridge/t3_bridge.py (send_document preference), docs/api.md, docs/usage.md, board/static/guide.html, CHANGELOG.md, tests.

Brief: (a) missing/partial requirements; (b) behaviour not asked for; (c) implemented-looking-wrong, especially: is the `1/2` explanation in the diff correct given `verify_attempt`/`verification.maxAttempts` in watcher.py, and does the badge still mislead? Quote the spec line. Under 400 words. One-line count + worst finding.

### 2026-11-28 07:18 · assistant

I'll start by examining the diff and relevant files.

### 2026-11-28 07:20 · assistant

## Review — `git diff f357ca4...HEAD` (25b85cf)

**Count:** 7 findings — 1 missing scope, 2 wrong, 1 unrequested, 3 minor. `make check` passes (27 + suites, local run). Worst: **spec 2 is only cosmetically closed — the done-ticket badge still prints `x of 2`, and nothing tests it.**

### (a) Missing / partial
1. **C untouched.** Spec line 1: *"iyaa yang B C bisa"* — no PDF, no browser test in CI (`.github/workflows/check.yml` still only `make check`), no delete-ticket-with-thread. The HTML page may be meant as the PDF substitute, but neither CHANGELOG nor docs say so or defer the rest.
2. B(i) `fsState` ✓, B(ii) renderer deleted ✓, B(iii) `mkdtemp` ✓ and the hidden-path 403 is genuinely exercised (`server.py:125` checks path components). But the test still reads `test_folder_picker_..._stays_inside_home` while asserting `/tmp` (outside home) is **allowed** — name now contradicts the assertion.

### (c) Implemented-looking-wrong
3. **Badge still misleads (worst).** Spec: *"tiket sudah di 'Done' tapi kenapa reviewnya tuh '1/2' gitu, kenapa ga semua, coba cek secara proper."* New text is `review accept · attempt 1 of 2` — the same `x of 2` fraction, relabelled; the caveat lives only in `title=`, which is invisible on touch and flaky for AT. On ACCEPT the budget is irrelevant: drop the denominator (`review accept · first attempt`). No JS test asserts this string, so the change is unverified. **The diagnosis itself is correct**: `attach_verifier` increments to 1, ACCEPT leaves it there, `verification.maxAttempts` defaults to 2 (`watcher.py:541`), so the second slot is spare budget — `1/2` never meant half-done.
4. **Old reports break.** On this machine only 2 of 8 report files have `.html`. The dialog now unconditionally requests `?format=html` and has no markdown fallback, so a ticket deleted before this commit returns 404 → "Could not load the report" where markdown worked. The new `as_html` disk-fallback branch is untested.

### (b) Not asked for
5. Telegram now receives `.html` instead of `.md` (`bridge/t3_bridge.py`); neither spec line asked to change *delivery*, and Telegram treats `.html` as an opaque file. `write_report` also writes a second artifact while `docs/architecture.md` still documents one `report_path` file and `GET /api/report/<id>` without the variant.

Minor: `report_html` drops the `Started` row, prints a bare `Attempt 1` (the CHANGELOG claims the badge "says what it means" — the page now sent to Telegram doesn't), and renders `Attempt 0` if a verdict exists without an attempt.

**Verdict:** spec 2's cause is right, its fix is a relabel with the misleading fraction intact; spec 1's B is done well, C is absent.


## Links

- Back to [[t3-workflow Index]]
