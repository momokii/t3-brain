---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A3be3219f-2057-4f32-9c06-aedac79c22ce%3Adelegate-task%3A22c4f245-bf8b-47f3-808b-dc79b7c5c681"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-03T13:29:08.278Z"
provider: "pi"
created: "2026-12-03T13:26:23.229Z"
updated: "2026-12-10T13:30:06.569Z"
source: "t3"
generated: true
---

# Code review — Standards axis

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-03 13:26 · user

Act as the review sub-agent for this task.

You are the Standards reviewer for a two-axis code review. Read-only; do not mutate the tree, index, HEAD, or branch. Do not spawn subagents.

Fixed point: main = df9d92a0bb60580bddcf16cf4f5b50d9cb021315
HEAD: 035fb59da6244f99145919c1021dcd8475789044
Diff command: `git diff df9d92a...HEAD` (three-dot)
Commits: `git log --oneline df9d92a..HEAD`
Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening

Standards sources (read them):
- AGENTS.md (repo invariants and environment)
- README.md (usage/config)
- Makefile (CI/test contract)
- docs/architecture.md
- docs/security.md
- docs/api.md
- docs/security-hardening-plan.md
- tests/test_language.py (English guard)

Smell baseline (always applicable; judgement calls, repo standards override):
- Mysterious Name — name doesn't reveal what it does/holds. → rename.
- Duplicated Code — same logic shape in multiple hunks/files. → extract shared shape.
- Feature Envy — method reaches into another object's data more than its own. → move method.
- Data Clumps — same fields/params travel together. → bundle into a type.
- Primitive Obsession — primitive/string stands in for a domain concept. → small type.
- Repeated Switches — same switch/if-cascade on same type recurs. → polymorphism/shared map.
- Shotgun Surgery — one logical change forces scattered edits across many files. → gather.
- Divergent Change — one file edited for unrelated reasons. → split.
- Speculative Generality — abstraction/params/hooks for needs the spec lacks. → delete/inline.
- Message Chains — long a.b().c().d() navigation. → hide behind one method.
- Middle Man — class/function mostly delegates. → cut it.
- Refused Bequest — subclass ignores/overrides most inherited behavior. → composition.

Report — per file/hunk where relevant — (a) every place the diff violates a documented standard: cite the standard (file + the rule); and (b) any baseline smell you spot: name it and quote the hunk. Distinguish hard violations from judgement calls; documented-standard breaches can be hard, but baseline smells are always judgement calls, and a documented repo standard overrides the baseline. Skip anything tooling enforces. Under 400 words. Focus on the diff, not the whole repo.

### 2026-12-03 13:26 · assistant

I'll start by reading the standards sources and the diff.

### 2026-12-03 13:28 · assistant

## Standards review — `df9d92a..035fb59`

### Hard violations (documented standards)

1. **AGENTS.md → "When behaviour changes, update the document that owns it in the same commit (… endpoints → `docs/api.md`)."** Commit `e8fa36e` changes the endpoint contract — `_payload()` now returns `400` for a missing/negative/non-integer `Content-Length`, `413` over `max_json_bytes`, and `/api/watcher/run` returns `409` "a watcher run is already active" — but `docs/api.md` is untouched in that commit; the doc arrives two commits later (`9ccf8e2`, `d944218`).

2. **AGENTS.md → Git: "One logical change per commit."** `1bf55dc fix: reject blank backup paths and unify the health payload` is two independent changes: `tickets/cli.py` `explicit_path` + blank-env handling in `tickets/backup.py`, and the `health_payload()` extraction in `board/server.py`. `e8fa36e` likewise binds body caps to the watcher lock.

3. **Gap (endpoint list incomplete, same rule):** `board/server.py` adds a `POST /healthz` branch justified by a fresh comment ("Legacy alias …"), yet the route table in `docs/api.md` lists only `GET /healthz`. `docs/api.md` also says `/metrics` returns `text/plain; version=0.0.4` while `METRICS_CONTENT_TYPE` appends `; charset=utf-8`.

### Baseline smells (judgement calls)

- **Duplicated Code / Primitive Obsession — snapshot stamp knowledge in three places.** The naming convention is written in `tickets/store.py:806` (`strftime("%Y%m%d-%H%M%S")`), re-declared as `BACKUP_STAMP_FORMAT` in `board/server.py` and re-parsed in `last_backup_age_seconds`, then re-derived a third time in `backup.py`: `stamp = db.name[len(prefix):-len(suffix)]`. A stamp type owned by the store would remove both copies.
- **Shotgun Surgery — `tickets/backup.py`.** Adding one family needs four edits (`FAMILIES`, `FAMILY_KEYS`, the `sources` dict in `backup_snapshot`, the CLI print loop in `tickets/cli.py`), so the comment "one family per line, pruned independently" is untrue. One table of `(key, glob, is_dir)` would do.
- **Duplicated Code — `health_payload` vs `metrics_text`.** Both gather the identical four values (`summary()`, `heartbeat_age_seconds`, `pending_approvals`, `last_backup_age_seconds`); the "same aggregates" promise can drift. `1bf55dc` de-duplicated GET/POST `/healthz` but not these two.
- **Mysterious Name / hidden side effect — `_with_nonce`.** It both mutates `self._csp_nonce` (consumed later by `_security_headers`) and rewrites HTML by `raw.replace(b"<script", …)`; any literal `<script`/`<style` inside page text or JS strings gets corrupted, and an already-nonced tag gets a second attribute.
- **Brittle test — `tests/test_board.py::test_former_inline_styles_are_named_classes`** asserts `source.count('class="dialog-note"') == 2` and exact selector strings: a change detector over the stylesheet, not behaviour.
- **Hermeticity — `setUp` sets `T3_BACKUPS_DIR` and never restores it**, leaking into later modules in the same `discover` process (AGENTS.md Environment: keep tests hermetic).

Verified: CSP hash matches the vendored stylesheet text, `docs/verification-assumptions.md` §3.1 claims resolve against `watcher.py:709/792/843`, and no Indonesian text entered the diff.


## Links

- Back to [[t3-workflow Index]]
