# Research: a portable second brain for this machine

Question: can the work that happens in T3 (threads, tickets, reports) become a durable, searchable,
machine-independent knowledge base — openable in Obsidian, exportable to any other machine — without
hand-copying anything?

Answer: yes, as a **folder of Markdown generated from read-only sources**, plus manual zones that only a
human writes. This note records what the primary sources say, what was built, and what was rejected.

## What the primary sources establish

| Finding | Source |
|---|---|
| A vault **is a folder**; notes are plain Markdown files, so any sync or backup tool can move it | `[obsidian-sync]` |
| Obsidian keeps per-vault configuration in `.obsidian/` (app settings, plugins, workspace layout) | `[obsidian-config]` |
| Note metadata is **YAML frontmatter**, called properties; values are meant to be small and machine-readable | `[obsidian-properties]` |
| Internal navigation is `[[wikilinks]]`, resolved by note name | `[obsidian-links]` |
| Sync methods: first-party Obsidian Sync (paid), iCloud/OneDrive/Google Drive with platform caveats, Syncthing, and version control (Git) | `[obsidian-sync]` |
| **Syncing is not a backup**: sync makes devices equal, so a deletion propagates; a backup is a one-way copy elsewhere | `[obsidian-backup]` |
| Obsidian Sync can run headless on a server, but it is a paid service | `[obsidian-headless]` |

## What T3 exposes (measured on this machine)

| Data | Location | Notes |
|---|---|---|
| Projects | `projection_projects` | `title`, `workspace_root`, `updated_at`, `deleted_at` |
| Threads | `orchestration_v2_projection_threads` | `title`, `project_id`, `created_at`, `updated_at`, `default_provider`, `deleted_at` |
| Status | `orchestration_v2_projection_runs` | latest `ordinal` row gives the current status |
| Messages | `orchestration_v2_projection_messages` | `role`, `created_at`, and `payload_json.text` |
| Tickets | `~/.local/state/t3-workflow/tickets.sqlite` | status, priority, model, proof, branch, PR link, thread id |
| Reports | `~/.local/state/t3-workflow/reports/` | the Markdown produced when a ticket finishes |

All reads use `mode=ro`; the exporter never writes to T3.

## Decisions

1. **Folders for generated zones, flat for manual zones.** The installed Obsidian skill recommends a
   flat vault with index notes, which suits hand-written notes. Generated content does not: one project
   can hold dozens of threads and hundreds of tickets, and a flat folder would collide and make
   `git status` unreadable. Generated material lives in `10 Projects/<project>/`; manual notes stay in
   `20 Areas/`, `30 Resources/`, `40 Archive/` with index notes.
2. **Unique basenames everywhere.** Wikilinks resolve by name, so `_index.md` per project and
   `T-0001.md` for both a ticket and its report were wrong. Index notes became `<project> Index.md`,
   reports became `Report T-0001.md`, thread notes carry the first eight characters of their id.
3. **A generated marker.** Every generated note has `generated: true`; the exporter refuses to overwrite
   a file without it, so a hand-written note can replace a generated one and survive the next sync.
4. **Idempotent and self-pruning, archive by default.** Unchanged files are not rewritten. A generated
   note whose source vanished moves to `40 Archive/` with `deleted_in_source: true` and `archived_at`;
   `--purge` deletes instead. The prune keeps a `keep_paths` set rather than a "written" set — the first
   version archived unchanged files, which the checker caught. Two guards keep it safe: a missing or
   locked T3 database skips pruning entirely, and notes outside `--limit` stay because the keep set is
   built from every active source, not only the rendered page.
5. **Truncation is explicit.** The last 200 messages per thread and 4.000 characters per message, with a
   marker. A knowledge base that silently drops half a page is worse than one that says where it stopped.
6. **No secrets.** Tokens, keys and `.env` files never enter the vault; configuration stays in
   `~/.config/…` at mode 600. The vault is meant to be synced and archived.
7. **Sync and backup are separate.** Git gives history and rollback; Syncthing/Obsidian Sync equalise
   devices; `make export` produces a snapshot for a machine with no git access. A deletion in one device
   must never be the only copy — that is the documented trap `[obsidian-backup]`.
8. **No Obsidian process on the server.** The vault is written as files; Obsidian is the reader on the
   device that opens it. Running Obsidian headless requires the paid sync service `[obsidian-headless]`.

9. **One external watcher, not an Obsidian plugin.** A systemd user timer runs a Python script that
   writes `90 Meta/Status.md` and commits; the vault stays dependency-free, and `Persistent=true`
   catches up after a missed run `[systemd-timer]`. Obsidian plugins would tie the automation to one
   application and one device.
10. **Archive rather than delete.** A second brain that mirrors deletions is not durable; archiving
    keeps the history searchable while `Status.md` and the project indexes still reflect the live T3
    state. `--purge` remains for a genuinely clean mirror.
11. **A separate repository at `~/brain`.** A vault is data with its own sync and backup rhythm; nesting
    it inside `personal_prjct/` would mix two histories and complicate portability. It is registered as a
    T3 project so agents can work on it like any other.
12. **Lookup is a CLI over Markdown.** `bin/brain` answers `status`, `search`, `thread`, `ticket` from
    files, so a harness can read the knowledge base when T3 or its database is unavailable.

13. **Settled is a property, not a status.** The note carries `settled` and `settled_at`, taken from T3's
    `settledAt` payload with a fallback to `completed`/`idle`, so Obsidian can filter settled threads without
    knowing T3's status vocabulary.
14. **A failed push fails the unit.** Pushing over a flaky link is normal on a laptop; retrying three times
    with backoff and then exiting non-zero turns a silent divergence into an alert. Local commits remain, so
    the next run pushes them.
15. **Qualify generated names with the project.** Ticket ids restart per project, so `T-0004` named two
    different tickets in `t3-workflow` and an e2e project; the duplicate basename broke every `[[T-0004]]`
    link. Names are now `<project> T-0004` and `Report <project> T-0004`.
16. **Reactivation removes the archived twin.** A note that reappears while its archived copy remains
    produces the same duplicate. One sync deletes the archive copy, then renders the live note.
17. **A partial source read disables pruning.** T3's database, the ticket database and the report
    directory must all be readable; otherwise a lock or missing file looks like "everything was deleted".
18. **Nothing unverified is committed.** The watcher runs the vault checker (links, duplicates, secrets,
    symlink escapes) before staging; a failure aborts the commit and alerts, so the remote only receives
    content that passed the same rules as `make check`.

## Rejected

| Option | Why |
|---|---|
| Obsidian Sync (first-party) | paid; the vault is already a folder, and Git + Syncthing cover the need here |
| iCloud / OneDrive / Google Drive | the official guide documents platform caveats and file-duplication risks, and none is first-class on Linux `[obsidian-sync]` |
| Git LFS for attachments | no attachments are exported; LFS adds a dependency for data the exporter does not produce |
| Exporting binary attachments | `t3 thread send` is text-only; attachments are paths, so there is nothing binary to copy |
| A database (SQLite) as the knowledge base | T3 already owns a database; the point of this layer is portable text, diffs and search |

## Verification

| Check | Result |
|---|---|
| `make test` | 6 tests: export shape, idempotency, manual-file protection, code-vs-link handling, broken links, duplicate names |
| `make sync` on the real data | 11 projects, 274 threads, 3 tickets, 2 reports |
| `make check` | **0 error**, 0 warning, 311 notes |
| Re-run `make sync` | `written=0` for unchanged content (idempotent) |
| Code that looks like a link | shell tests such as `[[ -e "$V" ]]` inside fenced/indented code are ignored |
| Prune | generated files without a source move to `40 Archive/`; `--purge` deletes; manual notes are never touched |

## Sources

- `[obsidian-sync]` <https://github.com/obsidianmd/obsidian-help/blob/master/en/Getting%20started/Sync%20your%20notes%20across%20devices.md>
- `[obsidian-backup]` <https://github.com/obsidianmd/obsidian-help/blob/master/en/Getting%20started/Back%20up%20your%20Obsidian%20files.md>
- `[obsidian-properties]` <https://github.com/obsidianmd/obsidian-help/blob/master/en/Editing%20and%20formatting/Properties.md>
- `[obsidian-links]` <https://github.com/obsidianmd/obsidian-help/blob/master/en/Linking%20notes%20and%20files/Internal%20links.md>
- `[obsidian-config]` <https://github.com/obsidianmd/obsidian-help/blob/master/en/Files%20and%20folders/Configuration%20folder.md>
- `[obsidian-headless]` <https://github.com/obsidianmd/obsidian-help/blob/master/en/Obsidian%20Sync/Headless%20Sync.md>

---

## Integration contract (2026-11-28)

The full audit, quotes and source URLs are in `docs/integration-research.md`; the operational
interface is `docs/contract.md`. Decisions:

19. **One deep module, one thin CLI.** `tools/vault_api.py` owns scanning, parsing, naming,
    validation, the writer lock, atomic replace, checker rollback and optional Git commit;
    `bin/brain` only adapts arguments. Tests call the module directly, so the interface is the
    test surface.
20. **JSON envelope in, Markdown out.** External tools send validated JSON; the vault still
    receives ordinary Markdown with YAML frontmatter that Obsidian understands. No binary or
    nested YAML in v1.
21. **`source` + `source_id` is the idempotency key.** A retried webhook updates the same note
    instead of creating a duplicate; `id` and `created` stay stable.
22. **Writable zones only.** `00 Inbox`, `20 Areas`, `30 Resources`; `10 Projects` (generated),
    `40 Archive` and `90 Meta` are closed. A generated note is never an update target.
23. **A shared advisory lock plus atomic replace.** The watcher and the API both hold
    `.brain.lock` for the whole write/commit run; `write → fsync → rename → fsync(dir)` means a
    reader never sees a partial note. `flock` cannot stop a writer that bypasses the API, so the
    contract explicitly says not to.
24. **Explicit commit.** `brain put --commit` commits only that path; `--push` pushes. The
    watcher keeps ownership of generated paths, so unrelated work-in-progress is never swept in.
25. **Map to MCP, do not claim it.** `get/search/put` correspond to MCP tools with JSON-Schema
    input and human-in-the-loop consent, but no MCP server is implemented in this version.

---

## Setup audit (2026-11-28, T-0003)

Question: is the current setup built the way the primary sources say it should be, and where does it
quietly disagree with them? Each item below was checked against the source, not against intuition, and
each fix has a regression test.

26. **A link is valid in the forms Obsidian documents.** `Internal links` states explicitly that
    `[[Three laws of motion]]` and `[[Three laws of motion.md]]` are equivalent, and that a link may carry
    a folder path (`[[Projects/Three laws of motion]]`); a non-Markdown file is linked by filename,
    extension included. The checker only accepted bare basenames, so a perfectly valid manual note was
    reported as a broken link — and because the watcher gates every commit on the checker, one such note
    would have blocked the whole sync and fired alerts. `check_vault.LinkTargets` now resolves basename,
    vault-relative path, `.md`-suffixed and filename forms.
27. **Case-only duplicates are a warning, not a pass.** Obsidian resolves links by name; the vault is
    meant to be synced to a tablet, which may use a case-insensitive filesystem where `Note.md` and
    `note.md` are the same file. The checker still fails on exact duplicates and now warns on case-only
    ones. A warning rather than an error keeps a cosmetic problem from blocking an unattended commit.
28. **`Persistent=` needs `OnCalendar=`.** `systemd.timer(5)` is explicit: catching up on runs missed
    while the machine was off "only has an effect on timers configured with `OnCalendar=`". The unit used
    `OnBootSec=` + `OnUnitActiveSec=`, so the persistence the README claimed never happened. The timer is
    now `OnCalendar=*:0/15` with `Persistent=true` and a boot-time run, and both units are versioned in
    `systemd/` so a clone can rebuild the automation (`make install-units`).
29. **Printing a timeout is not retrying it.** `git push` was called with a 120 s timeout and no
    `TimeoutExpired` handler, so an unreachable remote killed the unit with a traceback before the retry
    loop ran. Observed live while testing this change. All git calls now return a result, the push is
    retried three times with backoff, and the unit has a `TimeoutStartSec` so a stuck run cannot block
    every later one. `GIT_TERMINAL_PROMPT=0` keeps a credential prompt from hanging the unit.
30. **Archive and root index belong to the commit.** The watcher staged `10 Projects`, `Status.md` and
    `_sync.json` only. A pruned note lands in `40 Archive/` and `Home.md` is generated at the root, so
    both stayed untracked forever: the "durable" archive existed on one disk and a fresh clone silently
    lost it. The commit now names `40 Archive/` and `Home.md` too, and still uses a pathspec so a code
    change — or anything a human already staged — is never swept in. Verified live: a newly archived note
    was committed on the next run.
31. **Every note is scanned for secrets.** The detector ran only inside the five content folders, so a
    token in `Home.md` or a root-level note was invisible to a gate that claims to reject secrets. The
    scan now covers the whole vault, with `90 Meta/Templates` exempt for deliberate placeholders.
32. **Identity is not a free-text suffix.** `brain get` resolved `ref` against the last word of every
    basename, so `brain get index` could hit `<project> Index`. The suffix rule exists for
    `<project> T-0001`, so it now applies only to a `T-<digits>` ref, as `docs/contract.md` says.
33. **CI on the vault itself.** The three gates (`make lint`, `make test`, `make check`) are cheap, stdlib
    only and need no database — `.github/workflows/ci.yml` runs them on every push, so a broken note or a
    duplicate basename is caught by a second machine before it accumulates in history.
34. **Line endings are configuration, not luck.** `.gitattributes` pins `eol=lf` for text and marks the
    binary types, so an edit from another device cannot turn into a whole-file diff or a merge conflict.

A note on the archive: the notes archived before this audit keep their pre-rename basenames
(`T-0004.md`). They are a historical snapshot, their links still resolve inside the archive, and the
reactivation path removes them by ticket id and project — so they are left untouched rather than
rewritten.

Verification of this round: `make lint` clean, 52 tests green, `make check` **0 errors** on 355 notes,
`make export` and `make restore-check` clean, the timer reinstalled and observed firing on `OnCalendar`,
and a live watcher run committing an archived note.
