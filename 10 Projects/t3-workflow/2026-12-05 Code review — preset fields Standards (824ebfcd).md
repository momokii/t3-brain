---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ab9460649-7ca4-4418-b99f-12b49ccbbed7%3Adelegate-task%3A824ebfcd-f80c-475c-8f39-efb2418487dc"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-05T02:57:28.844Z"
provider: "pi"
created: "2026-12-05T02:56:06.410Z"
updated: "2026-12-12T02:57:37.328Z"
source: "t3"
generated: true
---

# Code review — preset fields Standards

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-05 02:56 · user

Act as the review sub-agent for this task.

Standards-axis review of a small UI change. Read-only; no subagents.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening
Fixed point: 716a939a2252f3e6887d21c91763697fa0354e12
HEAD: 2c75a4847b5dc25ceece4c4b37d9950e81eaa14a
Diff package:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/preset-field-visibility-research/review-716a939..2c75a48.diff

Standards sources: AGENTS.md, README.md, docs/usage.md, docs/browser-smoke.md.
Smell baseline: Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest. Baseline smells are judgement calls; documented repo standard wins; skip tooling-enforced issues.

Report per file/hunk: (a) documented standard violations with citation; (b) baseline smells with hunk quote; distinguish hard violations from judgement calls. Under 350 words.

### 2026-12-05 02:56 · assistant

I'll start by reading the diff and the standards sources.

### 2026-12-05 02:57 · assistant

## Standards-axis review — `716a939..2c75a48`

### Hard violations

**`docs/preset-field-visibility-research.md:3`** — `Scope: the board's **New ticket** dialog, not the adopt/edit dialogs.` The code contradicts it: `#dlg-ticket` is the same dialog for editing (`index.html:2227` sets `Edit ${ticket.id}`) and the change calls `syncPresetFields(form)` in `openEditDialog` (`index.html:2262`); `applyProjectDefaults` — shared by both flows — also ends with `syncPresetFields(form)` (`:1524`). AGENTS.md:5–7 requires the change to update the document that owns the behaviour; `docs/usage.md:261` still describes **Edit** as changing "preset" only. Either the doc's scope line is wrong or edit-mode hiding is undocumented.

### Judgement calls

**`board/static/index.html:674-676 / 1422-1442`** — Duplicated Code. The manual hint exists twice: markup `A preset fills the harness and model at once. Leave it empty to choose manually below.` and JS `hint.textContent = ... 'A preset fills the harness and model at once. Leave it empty to choose manually below.'`. One copy is the initial state, the other the reset state; they will drift.

**`board/static/index.html:1422`** — Mysterious Name + flag argument. `syncPresetFields(form, applyPreset = false)` writes preset values, toggles `hidden`, rewrites `required` and replaces hint copy; "sync" hides the write half, and the boolean selects two behaviours.

**`board/static/index.html:1417, 1423-1433`** — Feature Envy / inconsistent seam. It takes `form` but reads `form.provider.value`/`form.model.value` while fetching the elements it mutates from globals (`document.getElementById('manual-model-fields')`).

**`board/static/index.html:1574-1575`** — Duplicated Code (redundant call).
```
applyProjectDefaults(form);
syncPresetFields(form);
```
`applyProjectDefaults` already ends with `syncPresetFields(form)` (`:1524`), so the second call is dead.

**`board/static/index.html:1569-1570`** — Duplicated Code: the new `presetFor(form)` helper is not reused; `const presets = (state.catalog && state.catalog.presets) || []` is repeated there and in `fillPresets` (`:1411`).

**`tests/browser/smoke.js` (checkPresetFields)** — `await page.waitForTimeout(100)` fixed sleeps instead of a `waitForFunction`; flaky by construction. Elsewhere the script waits on conditions, and `docs/browser-smoke.md` offers `T3_SMOKE_TIMEOUT` for waits, not sleeps. Not a documented breach.

**`tests/test_board.py:1080-1087`** — source-substring assertions (`'fields.hidden = !show'`) are brittle, but match existing repo precedent; skipped.

No violation found for CHANGELOG/README/`docs/usage.md`/`docs/browser-smoke.md` content accuracy (all match the shipped behaviour).

Skills used: `code-review` (standards axis).


## Links

- Back to [[t3-workflow Index]]
