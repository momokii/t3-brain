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

1. **Archiving instead of deleting is not implemented.** The spec calls the vault a durable copy, but a
   deleted source deletes the note. Proposal: move pruned notes to `40 Archive/` (with a `deleted_in_source:
   true` field) instead of unlinking; keep the checker green.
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
