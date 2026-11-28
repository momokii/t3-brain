# Code review — brain

Two-axis review of the whole repository (fixed point: the initial commit, so the diff is everything).

| Item | Value |
|---|---|
| Fixed point | `ae6489c` (first commit); `git diff ae6489c..HEAD` plus the initial tree |
| Standards sources | `README.md`, `90 Meta/Conventions.md`, `AGENTS.md`, plus the Fowler smell baseline |
| Spec sources | `RESEARCH.md` §Decisions (8 decisions) and `README.md` |
| Reviewer | the same agent that wrote the code, in two explicit passes (no separate sub-agents: model lock) |

---

## Standards

### Hard violations (fixed during this review)

1. **The project filter was applied in two different ways.** `--project` matched projects by substring but
   threads by exact title, so `--project boxbox` selected the project and zero threads:
   `projects = [p for p in projects if project_filter.lower() in p["title"].lower()]` against
   `t.get("project").lower() == project_filter.lower()`. Fixed: both now use one SQL predicate before the
   limit.
2. **The thread `LIMIT` ran before the project filter.** A filtered sync could silently miss older
   threads of the project it was asked for. Fixed: the filter is inside the query
   (`t3_threads(con, limit, project)`), so `LIMIT` applies to the filtered set.
3. **Reports were routed to a hard-coded project.** `projects_dir / "t3-workflow" / "Reports"` ignored the
   ticket's own `project` column. Fixed: the report follows `report_project[ticket_id]`.
4. **`README.md` overstated idempotency.** "A second run writes nothing if nothing changed" is true, but a
   thread T3 is still writing to does change. Fixed: the sentence now says so.

### Judgement calls (open)

5. **Divergent Change — `sync()` is four jobs in one function** (`tools/sync_t3.py:299`): read the
   sources, render notes, write files, prune. Splitting into `read_sources`, `render`, `write_notes`,
   `prune` would make each part testable in isolation.
6. **Primitive Obsession / Data Clumps — `stats` is an ad-hoc dict** (`:300`) with seven counters, a list
   and two sets, passed through every writer. A small dataclass (`SyncStats`) removes the string keys.
7. **Duplicated Code — the project folder and index name are computed three times** (`:317`, `:328`,
   `:374`): `slug(project_title, 50)` appears in each loop. One `project_paths(title)` helper would keep
   the naming rule in a single place.
8. **Mysterious Name — `write()`** (`:77`) does existence checks, the manual-file guard, statistics and
   IO. `write_generated_note()` would say what it refuses to do.
9. **Prune deletes knowledge.** `stale.unlink()` (`:390`) mirrors T3, so a thread deleted in T3 disappears
   from the vault. That is defensible for a mirror and questionable for a "durable second brain". See the
   Spec axis — this is the one item that needs the owner's decision.

---

## Spec

### Implemented as specified

- **Folders for generated zones, flat for manual zones** — `10 Projects/<project>/` versus `20 Areas/`,
  `30 Resources/`, `40 Archive/`.
- **Unique basenames** — `<project> Index`, `Report T-0001`, thread notes with a short id. Enforced by
  `tools/check_vault.py` (duplicate basename is an error).
- **Generated marker and manual-file protection** — `write()` refuses to overwrite a file without
  `generated: true`, proven by `test_manual_note_is_never_overwritten`.
- **Idempotent sync with pruning** — unchanged files are not rewritten; generated files without a source
  are removed. The two prune bugs found earlier (unchanged files, and `--project` deleting other
  projects) are fixed and guarded.
- **Explicit truncation** — 200 messages and 4.000 characters, marked in the note.
- **No secrets** — a scan of `10 Projects/` for token and key patterns returns nothing.
- **Sync versus backup** — documented, with Git, Syncthing/Obsidian Sync and `make export` given distinct
  roles.

### Missing or partial

1. **Archiving instead of deleting — resolved.** Pruned notes now move to `40 Archive/` with
   `deleted_in_source: true` and `archived_at`; `--purge` opts into deletion. Two tests cover both paths.
2. **Backup is documented, not automated.** There is no timer that runs `make sync` and commits, and no
   remote. Until both exist, "backup" depends on the owner remembering.
3. **Attachments are not exported** — declared as a limitation, not a defect: `t3 thread send` is
   text-only.
4. **`Home.md` only links generated project indexes.** Manual areas are described as paths, not links,
   because a fresh vault has no notes there yet. Acceptable, but a one-time manual `Areas Index` would
   close it.

### Scope creep

- `--limit`, `--project`, `--dry-run`, `Home.md` and the report copies were not in the original spec.
  Each earns its place; none contradicts a spec decision.

---

## Summary

- **Standards**: 9 findings — 4 hard violations (all fixed in `d74bb90`), 5 judgement calls (the first
  four have concrete refactors; the fifth is a design question).
- **Spec**: 4 gaps — 2 partial (archive-on-delete, automated backup), 1 declared limitation, 1 cosmetic.
  Worst spec issue: pruning currently destroys history that the spec calls durable.

Verification at review time: 9 tests green, 304 notes, `make check` 0 errors, export extracts and checks
clean on a copy.

---

## Round 2 — watcher, lookup and archive (fixed point `2380de3`)

Diff: `git diff 2380de3..HEAD` — `tools/watch.py`, `bin/brain`, sync archive/limits, timer units, docs.
Spec sources: `RESEARCH.md` decisions 9–12, `README.md` automation section.

### Standards

Hard violations, all fixed in this round:

1. **`Status.md` carried an update timestamp**, so the 15-minute timer rewrote it and committed every run
   (~96 empty commits/day). The body is now compared without the timestamp.
2. **The watcher staged the whole tree** (`git add -A`), so uncommitted code and manual notes were swept
   into `chore(sync)` commits. It now stages only `10 Projects/`, `90 Meta/Status.md`, `90 Meta/_sync.json`.
   A test proves an unrelated code change stays uncommitted.
3. **`_sync.json` stored per-run counters and a timestamp**, which produced a commit even on a quiet run.
   It now stores source paths, counts and archive numbers, and is rewritten only when those change.
4. **Quoted frontmatter (`type: "thread"`) broke link extraction**, so running threads appeared unlinked.
   The parser now accepts quoted and unquoted values.

Judgement calls (open):

5. **Duplicated Code — frontmatter is parsed in three places** (`tools/watch.py`, `tools/check_vault.py`,
   `bin/brain`) and written in a fourth (`tools/sync_t3.py`). One small `frontmatter` module would make the
   format single-sourced.
6. **Divergent Change — `sync()` still reads, renders, writes and prunes** (`tools/sync_t3.py:299`).
7. **Primitive Obsession — `stats` is an ad-hoc dict** passed through every writer.
8. **Duplicated naming — project slug and index name are computed in several loops**; they must agree
   because basename uniqueness is load-bearing.
9. **`bin/brain` re-implements frontmatter parsing** rather than sharing the reader.

### Spec

Implemented and verified:

- **Archive instead of delete** (decision 10): pruned notes move to `40 Archive/` with `deleted_in_source`
  and `archived_at`; `--purge` deletes. Two tests cover both paths.
- **Separate repository + T3 project** (decision 11): `~/brain`, registered as project `brain`.
- **One external watcher** (decision 9): `brain-sync.timer` every 15 minutes, `Persistent=true`, commits
  only generated paths, `OnFailure` to the existing Telegram alert.
- **Status feed**: services, T3 counts and running threads with links, tickets, approvals, stale tickets,
  Pi/OpenCode sessions; verified with 320 notes and `make check` 0 errors.

Missing or partial:

1. **No remote and no push.** The vault is backed up only on this disk; a disk failure loses both the vault
   and its history. This is the one blocker to calling it production-ready.
2. **No device sync.** Obsidian has not been opened against the vault on a tablet/phone; Syncthing or a
   clone is still to be set up.
3. **No restore drill from a clone.** Export/extract is verified; `git clone` restore is not.
4. **Attachments remain out of scope** (T3 text-only), as declared.
5. **Commit cadence follows T3 activity.** When threads are active, notes change and the timer commits —
   correct, but the history grows quickly; a periodic squash policy may be wanted later.

### Architecture candidates (deepening opportunities)

| Candidate | Files | Why it matters | Strength |
|---|---|---|---|
| `frontmatter` module (`read`, `write`) | watch, check, brain, sync | removes four implementations of one format; the interface becomes the test surface | **Strong** |
| `ProjectRef` value type (`title → folder`, `index name`) | sync | one place owns the naming rule that keeps wikilinks unambiguous | **Strong** |
| Split `sync()` into reader / renderer / writer / pruner | sync | each part becomes testable without a temp DB and a vault | Worth exploring |
| `SyncStats` dataclass | sync, watch | removes string-keyed counters and makes the manifest contract explicit | Worth exploring |
| `StatusReport` builder separated from collection | watch | rendering becomes testable without calling systemd or SQLite | Speculative |

## Summary (round 2)

- **Standards**: 9 findings — 4 fixed (timestamp commits, over-broad staging, volatile manifest, quoted
  frontmatter), 5 judgement calls with a clear first refactor (`frontmatter` module).
- **Spec**: 5 gaps — the load-bearing one is the missing remote/push; the rest are device sync, a clone
  restore drill, attachments, and commit-history growth.
- Verification at review time: **18 tests** green (five consecutive runs), **320 notes**, `make check`
  **0 errors**, timer active, export extracts and checks clean.

---

## Round 3 — publication (2026-11-28)

| Item | Result |
|---|---|
| Repository | private `https://github.com/momokii/t3-brain.git`, branch `main`, tracking `origin/main` |
| First push | `9e8ca56…`, local and remote identical |
| Restore drill from the remote | `git clone` → 320 notes → `check_vault` **0 errors**; `bin/brain recent` works without any database |
| Watcher push | `brain-sync.service` now runs `--push`; a manual trigger logged `git: commit + push` and the remote head matched local (`714a2b0…`) |
| README | rewritten as an end-to-end guide with three Mermaid diagrams (architecture, sync sequence, automation); all three render through mermaid-cli without errors |
| Privacy | repository is private; no secrets in the vault (scan returns 0 files) |

Remaining, unchanged from round 2: device sync (tablet/phone via Syncthing or Obsidian Sync), attachment
export (out of scope by design), and periodic squash of the automatic sync commits if the history grows
uncomfortably.

---

## Round 4 — lifecycle guards (2026-11-28)

| Finding | Severity | Status |
|---|---|---|
| A missing or locked T3 database made the thread list empty, so the prune would have archived every generated note | hard | fixed: prune is skipped when the source cannot be read |
| `--limit` (300) also bounded the keep set: once the thread count passed it, older live threads would be archived silently | hard | fixed: the keep set is built from every active thread, ticket, report and project index, independent of the render limit |
| The README did not state what happens to a settled or deleted thread | spec | fixed: a lifecycle table now documents both, including the archive path and link behaviour |

Two tests cover the guards (`test_missing_database_never_archives`, `test_limit_does_not_archive_threads_outside_it`).
The deleted-thread path was already covered. 20 tests green; 321 notes; `make check` 0 errors. The nine
threads deleted in T3 before this vault existed have no notes, so `40 Archive/` is legitimately empty.

---

## Round 5 — security and lifecycle gaps (2026-11-28)

| Finding | Severity | Status |
|---|---|---|
| The watcher committed without running the checker, so a broken link or a duplicate basename could reach the remote unattended | hard | fixed: `verify_vault()` runs before staging; any error aborts the commit and fails the unit (alert) |
| A token pasted into a T3 message would be exported, committed and pushed | hard | fixed: the checker flags bot tokens, PATs, API keys and private-key headers inside the vault's content zones |
| `write()` followed symlinks, so a link inside the vault could redirect a write outside it | hard | fixed: symlink targets are skipped and reported; the checker also fails on a symlink escaping the vault |
| Settled threads carried no property, so filtering them in Obsidian required knowing T3 statuses | spec | fixed: `settled` + `settled_at` on thread notes, derived from `settledAt` with a `completed`/`idle` fallback |
| Restore drill lived only in the README | spec | fixed: `make restore-check` clones the remote and validates the clone |
| A failed push was logged but the unit exited 0, so the local repository could drift ahead of the remote with no alert | hard | fixed: three attempts with backoff, then exit non-zero so `OnFailure` fires; observed live during review (port 443 unreachable) |
| Ticket ids repeat across projects, so `T-0004.md` existed twice and `[[T-0004]]` was ambiguous; the checker rejected the vault after an e2e project was archived | hard | fixed: `<project> T-0004` and `Report <project> T-0004`, links updated, 26 tests |
| A deleted ticket that still had a report was unlinked instead of archived (reports fed the same active-id set as tickets) | hard | fixed: separate ticket/report sets; regression test `test_deleted_ticket_with_a_report_is_archived_not_deleted` |
| An archived note could keep a twin when its source reappeared | hard | fixed: the sync removes the archived copy for every live path and for every active archived ticket/report |
| Pruning treated an unreadable ticket database as "all tickets deleted" | hard | fixed: prune requires T3, ticket DB and reports directory to be readable |

Verification: 22 tests green, 328 notes, `make check` 0 errors, `make restore-check` clean, timer pushes.

---

## Round 6 — integration surface (2026-11-28)

Question: can another tool GET or PUSH safely, and does the structure match documented best
practice? Sources and the audit are in `docs/integration-research.md`.

| Finding | Severity | Status |
|---|---|---|
| PUSH had no interface: a tool had to invent a filename, frontmatter and links, then hope the checker passed; retries created duplicates | hard | fixed: `brain put` / `tools/vault_api.py`, with `source` + `source_id` as the idempotency key |
| GET was human text only; machine callers scraped `brain search` output | spec | fixed: `get`, `search` and `recent` accept `--json` with a stable shape |
| The timer and an external writer could interleave; Git index races were possible | hard | fixed: both take `.brain.lock` for the whole write/commit run (`flock` is advisory, so the watcher and API share it) |
| A tool could not own a note: manual notes had no id or provenance, so updates were guesswork | hard | fixed: `id`, `type`, `title`, `source`, `source_id`, `schema_version`, `created`, `updated` in the envelope |
| Frontmatter was convention-only and `Conventions.md` still documented bare `T-0001.md` | spec | fixed: `docs/contract.md`, updated Conventions/Inbox Guide/README/AGENTS |
| Symlink check ran after `resolve()`, so a symlinked zone could pass | hard | fixed: the lexical path is checked before resolving; regression test `test_symlinked_zone_is_rejected` |
| `extra` could shadow `id`/`title`/`source`, letting a payload rewrite identity fields | hard | fixed: reserved names rejected |
| A post-write checker error could leave a note on disk | hard | fixed: new errors restore the previous bytes (update) or remove the new file (create); tested |
| Writing Markdown directly still bypasses the lock | judgement | documented as unsupported; advisory locks cannot stop a writer that ignores them |
| No remote transport (HTTP/MCP) exists | judgement | out of scope; the CLI is the transport-neutral contract, MCP mapping documented but not claimed |

Verification: 43 tests green, 350 notes, `make check` 0 errors, `make restore-check` clean,
`brain put` create/update smoke-tested in a temporary vault.

---

## Round 7 — setup audit (2026-11-28, T-0003)

Question: does the built system match the primary sources, or has it drifted into conventions of its
own? Full reasoning and sources in `RESEARCH.md` §Setup audit (decisions 26–34).

| Finding | Severity | Status |
|---|---|---|
| The checker called the documented `[[Note.md]]` and `[[Folder/Note]]` link forms "broken". Since the watcher gates every commit on the checker, one valid manual note would have blocked all sync commits and fired alerts | hard | fixed: `LinkTargets` resolves basename, vault-relative path, `.md` form and attachment filename; regression test covers all five forms |
| A pruned note landed in `40 Archive/` and `Home.md` is generated at the root, but neither was ever staged: the archive stayed untracked, so a fresh clone lost the history the archive exists to keep. Observed live — an archived report was sitting untracked | hard | fixed: both are in the commit's path list, still with a pathspec so foreign staged work is untouched; test asserts the archive and `Home.md` become tracked |
| `git push` had a 120 s timeout and no `TimeoutExpired` handler, so an unreachable remote crashed the unit with a traceback *before* the retry loop; observed live during this round | hard | fixed: `git()` returns a result for timeout/OSError, the push retries 3× with backoff and fails the unit cleanly; unit test fakes the timeout and asserts 3 attempts |
| `Persistent=true` was set on a timer without `OnCalendar=`, where systemd documents it as inert — the "catch up after a missed run" claim was false | hard | fixed: `OnCalendar=*:0/15` + `Persistent=true` + `OnBootSec=3min`; both units now live in `systemd/` with `make install-units` |
| The secret scan only covered the five content folders, so a token in `Home.md` or a root note passed a gate that claims to reject secrets | hard | fixed: every note is scanned, `90 Meta/Templates` exempt; test writes a fake token in `Home.md` |
| The status feed linked a stale ticket as `[[T-0001]]`, but ticket notes are `<project> T-0001`; the first stale ticket would have been a broken link and blocked commits | hard | fixed: the link uses the qualified basename; `ticket_activity` now selects `project` and the test asserts the link |
| `watch.commit` declared `-> str` but returned a `(ok, message)` tuple, and returned a bare string when no generated path existed — `ok, message = commit(...)` would raise `ValueError` | hard | fixed: one return type; test calls it on an empty vault |
| `sync_t3._sync`'s early return (manifest unchanged) skipped `con.close()`, so the read-only connection leaked on the common quiet path | judgement | fixed: the manifest write is a flag instead of an early return |
| `brain get` matched the last word of every basename, so `brain get index` could resolve to `<project> Index` | judgement | fixed: the suffix rule applies only to a `T-<digits>` ref, matching `docs/contract.md` |
| `bin/brain` compared `note.path.relative_to(VAULT)` with an unresolved `VAULT`, which raises if `~/brain` is a symlink | judgement | fixed: `VAULT` is resolved once at import |
| Nothing ran the gates anywhere but this machine, and the automation existed only in `~/.config` | spec | fixed: `.github/workflows/ci.yml` runs `make lint`/`test`/`check`; the units are versioned in `systemd/` |
| A clone on another device could turn a one-line edit into a whole-file diff | spec | fixed: `.gitattributes` pins LF and marks binary types |
| `make export` shipped `.brain.lock` and `__pycache__`; `restore-check` was missing from `.PHONY` and failed obscurely with no remote | judgement | fixed: excludes, `.PHONY` and an explicit 2-exit when there is no remote |
| `90 Meta/Conventions.md` still documented `T-0001.md` and `Report T-0001.md` after names were project-qualified in round 5 | spec | fixed: the note, the link-form rules and `.md`/folder-path forms are documented |

Verification: `make lint` clean, **52 tests** green, `make check` **0 errors** on **355 notes**,
`make export` + `make restore-check` clean, a clean `git clone` passes `make test` and `make check`
(the CI path), the timer reinstalled and observed on `OnCalendar`.

Open: the machine could not reach `github.com:443` at the end of this round, so one `chore(sync)` commit
is local-only. The retry-and-alert path is the guard against silent drift: the timer keeps failing
cleanly until the link returns, then pushes.
