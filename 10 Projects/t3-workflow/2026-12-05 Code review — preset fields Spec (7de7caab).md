---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3Ab9460649-7ca4-4418-b99f-12b49ccbbed7%3Adelegate-task%3A7de7caab-8375-4248-aa14-b05b44d8e0c8"
project: "t3-workflow"
status: "completed"
settled: true
settled_at: "2026-12-05T02:57:56.645Z"
provider: "pi"
created: "2026-12-05T02:56:07.072Z"
updated: "2026-12-12T02:58:37.349Z"
source: "t3"
generated: true
---

# Code review — preset fields Spec

- Project: [[t3-workflow Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-05 02:56 · user

Act as the review sub-agent for this task.

Spec-axis review of a small UI change. Read-only; no subagents.

Repo: /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening
Fixed point: 716a939a2252f3e6887d21c91763697fa0354e12
HEAD: 2c75a4847b5dc25ceece4c4b37d9950e81eaa14a
Diff package:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/.superpowers/sdd/preset-field-visibility-research/review-716a939..2c75a48.diff

Spec source:
/home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/t3-workflow-hardening/docs/preset-field-visibility-research.md
User request: in the New ticket dialog, manual preset must show Harness/Model, and a named preset must hide them; switching back to manual shows them again; a ticket with an explicit provider/model override must not be silently overwritten.

Report: missing/partial requirements, unrequested behavior, and implementations that look wrong. Quote the spec line for each finding. Under 350 words.

### 2026-12-05 02:56 · assistant

I'll start by reading the spec and the diff.

### 2026-12-05 02:57 · assistant

**Spec-axis review — `716a939..2c75a48`**

Verified against the spec; `make check` green. Toggle core is correct: manual shows the wrapper, a matching preset hides it and drops `required`, switching back keeps values, an explicit override in the edit dialog is re-read and never re-applied (`syncPresetFields(form)` with `applyPreset=false`), and hidden fields still submit `profile/provider/model`, so server resolution is unchanged.

**1. Partial — a preset can silently yield a pair that is not the preset.** In `syncPresetFields`, `form.provider.value = preset.provider` no-ops when that harness is not in `enabledProviders()`, and `fillModels(form, preset.model)` falls back to the harness default when the preset's slug is absent (`index.html:1462-1465`). The mismatch trip then shows the group and labels it "This ticket has an explicit harness/model override", and submit sends that fallback, which outranks the preset server-side. Spec: *"**Named preset**: set `provider` and `model` from the preset, hide the group"* and *"do not silently overwrite it."* Reachable with a disabled harness or a renamed model in `config.json`.

**2. Partial — the override hint lies for a preset ticket with no explicit pair.** Same `overridden` expression. The edit path loads harness defaults, then `fillModels(form, '')`; a ticket with `model_profile` set but empty `provider`/`model` (allowed — *"Resolution order … ticket `provider`/`model` → ticket preset"*) shows the group plus "explicit override" although nothing is overridden. Spec: *"**Edit a ticket with an explicit provider/model that differs from its recorded preset**: show the group, because the ticket's explicit pair overrides the preset."* Showing is harmless; asserting a nonexistent override is not.

**3. Gap — contract items 2 and 4 are unverified.** The only new unit test asserts the presence of `'fields.hidden = !show'`, which passes even if the boolean is inverted. Spec: *"Static board test asserts the wrapper, `aria-controls`, dynamic hint and toggle function are present."* Nothing covers `required` clearing or the override path, so the spec's own *"make check and the browser smoke are the gate"* does not gate them.

**4. Unrequested / self-contradictory spec.** *"Scope: the board's **New ticket** dialog, not the adopt/edit dialogs."* conflicts with contract item 4, yet the diff wires the edit path (`:2262`). The safer reading was chosen, but the doc should say so. Also, the spec file is created in the same commit as its implementation, so its Before/Verification sections are self-describing rather than independent evidence.

Skills used: `code-review`.


## Links

- Back to [[t3-workflow Index]]
