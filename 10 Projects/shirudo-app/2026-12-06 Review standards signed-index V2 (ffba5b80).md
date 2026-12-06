---
type: "thread"
thread_id: "thread:delegated-task:command%3Amcp%3A62e3a2ed-9f21-47e8-8a7c-64c880a600b5%3Adelegate-task%3Affba5b80-18ca-4927-9bd1-7fa710fd8856"
project: "shirudo-app"
status: "completed"
settled: true
provider: "pi"
created: "2026-12-06T01:58:04.456Z"
updated: "2026-12-06T02:00:27.215Z"
source: "t3"
generated: true
---

# Review standards: signed-index V2

- Project: [[shirudo-app Index]]
- Status: `completed`
- Harness: `pi`

## Transcript

### 2026-12-06 01:58 · user

Act as the review sub-agent for this task.

You are the Standards axis of a code review. Do not edit files. Review only the diff `git diff f97f99a...HEAD` in /home/kelanach/Public/main-linux-kelanach/code-berkah-titipan-tuhan/code/personal_prjct/cybersec/shirudo/poc. Commits: f0cf63b, 48218fc.

Read the diff and the repo standards sources: AGENTS.md, CONTRIBUTING.md, docs/contributing.md, .editorconfig, scripts/lint.sh, plus any standards they reference. Also apply this smell baseline as judgement calls: Mysterious Name; Duplicated Code; Feature Envy; Data Clumps; Primitive Obsession; Repeated Switches; Shotgun Surgery; Divergent Change; Speculative Generality; Message Chains; Middle Man; Refused Bequest. Skip anything tooling already enforces. Repo standards override the baseline.

Focus on the new `scripts/e2e-registry-index.sh`, `shirudo-lab`, `Makefile`, `scripts/docs-check.sh`, and the new docs. Report per file/hunk: (a) documented-standard violations with the exact rule; (b) baseline smells with the hunk quoted. Distinguish hard violations from judgement calls. Under 400 words. End with the total findings and the worst issue, if any.

### 2026-12-06 01:58 · assistant

I'll start by examining the diff and the repo standards sources.

### 2026-12-06 01:58 · assistant

Now the actual diff. Let me read it in chunks.

### 2026-12-06 01:58 · assistant

Now the docs and spec diffs, plus comparison against sibling scripts.

### 2026-12-06 02:00 · assistant

## Standards review — `f97f99a...HEAD`

### Hard violation

**`scripts/docs-check.sh` (required list) + missing `scripts/lint.sh` hunk** — three new pages (`docs/choose-your-path.md`, `docs/signed-index.md`, `docs/registry-index.md`) were added to `docs-check.sh`'s `required` list and to the README index, but **not** to `scripts/lint.sh`'s 39-entry required list. Rule, verbatim: AGENTS.md *"Keep the README documentation index and `scripts/lint.sh` required-file list current when adding a page"*; docs/contributing.md *"If you add a page, link it from `README.md` and add it to the required-file list in `scripts/lint.sh`."* Nothing enforces this (docs-check never reads lint.sh), which is also why the two lists now diverge — **Duplicated Code** with no single source.

### Judgement calls (baseline)

**`scripts/e2e-registry-index.sh`**
- **Duplicated Code** — `cleanup()` is byte-identical to `scripts/e2e-registry-negative.sh` (`diff` of both bodies is empty); 4th copy. Belongs in `lib.sh`.
- **Duplicated Code / Data Clumps** — STEP 1 and STEP 5 are ~20/22 identical lines (build → extract → payload → push), differing only in version and `--new-index`; the `-e PACKAGE_NAME -e PACKAGE_REPO -e REGISTRY_PORT -e KEYS` clump repeats 3×.
- **Data Clumps** — `BPM_OCI_SCHEME=http NO_PROXY=10.0.2.2 no_proxy=10.0.2.2 shirudo-runtime bpm …` repeats 4×; wants a `vm_bpm` helper.
- **Mysterious Name** — `REPO_NAME="shirudo"` is both the `registries.d/keys` basename and the install *source*, alongside `INDEX_REPO`/`PACKAGE_REPO`. Also `chmod 644 "$dir"/index-config.*` hardcodes the basename instead of deriving it from `CONFIG_PREFIX`.
- **Speculative Generality** — `PAYLOAD_10=""` / `PAYLOAD_11=""` are always reassigned before use.

**`docs/registry-index.md`** — **Divergent Change**: the step table has 8 rows, the log banner it documents has 7 (`STEP 1/7`…`STEP 7/7`); row 3 says "Activate it with `image update`" where `STEP 3` is "target baseline".

**`lab/2026-12-06-signed-index-e2e.md`** — `payload_1.0.0` and `payload_1.1.0` are the *same* digest (`5c086e3c…`), yet both feed `--event=load:…` in the TPM chain prediction. Undiscussed.

No findings on `Makefile`, `shirudo-lab` (Repeated Switches in the dispatcher is established repo convention → baseline yields), `.editorconfig` (tabs, `set -euo pipefail`, quoting all conform), or the docs' diagram/marker rules (`signed-index.md` has a mermaid sequence diagram and `[docs]`/`[repo]`/`[inference]` markers).

**Total: 8 findings — 1 hard violation, 7 judgement calls.** Worst: the identical 1.0.0/1.1.0 payload digests, which make the "1.1.0 upgraded" TPM event indistinguishable from a 1.0.0 load — evidence weaker than the doc claims. The lint.sh omission is the only outright rule break.


## Links

- Back to [[shirudo-app Index]]
