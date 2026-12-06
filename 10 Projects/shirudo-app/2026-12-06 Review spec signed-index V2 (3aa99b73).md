---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A62e3a2ed-9f21-47e8-8a7c-64c880a600b5%3Adelegate-task%3A3aa99b73-aef3-405b-8dc0-722f859a05c2"
project: "shirudo-app"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-06T01:58:08.855Z"
updated: "2026-12-06T02:29:58.691Z"
source: "t3"
generated: true
---

# Review spec: signed-index V2

- Project: [[shirudo-app Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-06 01:58 · user

Act as the review sub-agent for this task.

You are the Spec axis of a code review. Do not edit files. Review only the diff `git diff f97f99a...HEAD` in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/shirudo/poc. Commits: f0cf63b, 48218fc.

Specs: spec/capability-map.md, spec/SPEC-audience-layering.md, spec/SPEC-signed-index-delivery.md. Read them fully and compare against the diff.

Report: (a) requirements the spec asked for that are missing or partial; (b) behaviour in the diff that was not asked for (scope creep); (c) requirements that look implemented but whose implementation looks wrong. Quote the spec line for each finding. Pay special attention to: core path unchanged, advanced placement, config-image activation, repo update/install, timer/service upgrade, tampered-index refusal, TPM evidence, docs/CLI/Make mappings, and claimed limits. Under 400 words. End with the total findings and the worst issue, if any.

### 2026-12-06 01:58 · assistant

I'll start by reading the specs and the diff.

### 2026-12-06 01:58 · assistant

Now the actual diff:

### 2026-12-06 01:59 · assistant

**Spec axis — `git diff f97f99a...HEAD` (f0cf63b, 48218fc)**

**(a) Missing / partial**

1. Audience-layering: “`README.md` — shorten the first-run feature inventory and link the router.” Diff only *adds* two rows (Signed-index delivery, Choose your path); the inventory grows. Router link done, shortening not.
2. Audience-layering: “`docs/cli.md` — show that advanced commands are optional.” No `optional`/`advanced` wording exists anywhere in `docs/cli.md`; only table/example rows were added.
3. Signed-index: “7. uninstall, restore the before state.” Step 5 writes `/etc/shirudo/bpm/environment` and step 3 runs `sysctl -w crypto.af_alg_restrict=0`; neither is reverted. Only reproducer/probe output is compared to `before_state`.
4. Docs claim `make e2e-registry-index INDEX_VM_NAME=poc-index`, but `INDEX_VM_NAME` is never declared (`?=`) or exported in `Makefile` (every other knob is). It works only because the empty value falls through to `${INDEX_VM_NAME:-poc-index}`.
5. “All earlier E2E contracts still pass” — `tasks/todo.md` ticks it, but no lab record or evidence for the three prior E2Es is in the diff.

**(b) Not asked for**

6. `docs/verification.md` deletes “Signed-index subscription” from the not-proved list and `lab/2026-12-04-gap-analysis.md` flips “Package timers/upgrade | Not covered” → “Covered”, yet the same diff admits “a real timer interval wait (the proof starts the service directly)” and no `shirudo-bpm-tree-sync.timer`. Spec keeps those out of scope (“Upatch-tree delivery…”).

**(c) Implemented but wrong**

7. **Worst:** 1.1.0 is byte-identical to 1.0.0 — the lab record prints `payload_1.0.0: 5c086e3c…` and `payload_1.1.0: 5c086e3c…`. Step 5 rebuilds the untouched `/tmp/index-pkg`, and there is no `[[ "$PAYLOAD_11" != "$PAYLOAD_10" ]]` guard. Spec: “push 1.1.0, run the repository service/timer, check version 1.1.0” — the version check passes on a metadata-only rebuild, and the TPM chain (`--event=load:…=$PAYLOAD_11`) collapses to four identical digests, so “TPM evidence verifies for the tested load/unload sequence” cannot distinguish an upgrade from reloading 1.0.0.
8. “6. corrupt the index blob”: the blob is chosen as the *largest file* under `$REGISTRY_ROOT/shirudo/bpm-index/blobs` (`sort -nr | head -1`), not by role; with a signature blob present this may corrupt the signature, not the index. Assertion is only non-zero exit + non-empty output — the `bpm repo update: Key was rejected by service` line the doc quotes is never asserted.

**Total: 8 findings. Worst: #7 — identical 1.0.0/1.1.0 payloads make the upgrade and TPM evidence pass vacuously.**


## Links

- Back to [[shirudo-app Index]]
