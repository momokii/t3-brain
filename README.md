# brain

A portable second brain: plain Markdown in folders, openable as an Obsidian vault, with the T3 part
generated from the machine that runs it.

The point is not to duplicate T3. It is to keep a **durable, searchable, machine-independent** copy of
what happened — projects, threads, tickets, reports — plus the notes that only a human can write.

## What is here

```
00 Inbox/          quick capture, emptied weekly
10 Projects/       GENERATED: one folder per T3 project
  <project>/
    <project> Index.md          index note for the project
    <date> <title> (<id>).md    one note per T3 thread, with transcript
    Tickets/T-0001.md           one note per ticket, with proof and links
    Reports/Report T-0001.md    the report produced when the ticket finished
20 Areas/          you: ongoing responsibilities
30 Resources/      you: reference material
40 Archive/        you: finished work; generated notes pruned from T3 land here
90 Meta/           conventions, templates, _sync.json (generated)
tools/             sync_t3.py (exporter), watch.py (status + commit), check_vault.py (validator)
bin/brain          lookup CLI for any harness (status, recent, search, thread, ticket)
tests/             5 tests for both tools
```

A note whose source disappears from T3 is **archived to `40 Archive/`** (with `deleted_in_source:
true` and `archived_at`), not deleted; `make sync --purge` opts into real deletion. The vault is meant
as a durable record, so the default keeps history.

This repository lives at `~/brain` on purpose: it is a separate git repository from
`personal_prjct/`, because a vault is a portable data repository with its own sync and backup rhythm,
and nesting it inside another repo would mix two histories. It can still be registered as a T3 project
(which it is), so agents can work on it directly.

`10 Projects/` is owned by the exporter. Everything else is yours. A generated file carries
`generated: true` in its frontmatter; the exporter refuses to overwrite a file without that marker, so a
hand-written note can replace a generated one safely.

## Daily loop

```bash
make sync      # pull T3 threads, tickets and reports into the vault
make check     # broken wikilinks, duplicate names, missing frontmatter
# open ~/brain as a vault in Obsidian
```

`make sync` is idempotent for unchanged data: a second run writes nothing if nothing changed. A thread
that T3 is still writing to is rewritten, because its content actually changed. It writes
`90 Meta/_sync.json` with counts and the source paths.

## Automation — the watcher

A systemd user timer keeps the vault current without an Obsidian plugin:

```bash
systemctl --user list-timers brain-sync.timer
journalctl --user -u brain-sync -n 20
```

| Unit | What it does | Schedule |
|---|---|---|
| `brain-sync.service` | runs `tools/watch.py --commit`: sync, write `90 Meta/Status.md`, commit if anything changed | oneshot |
| `brain-sync.timer` | triggers the service | 3 min after boot, then every 15 min (`OnUnitActiveSec`, `Persistent=`) `[systemd-timer]` |

`Status.md` is the state feed: service states, T3 thread counts and running threads (with links),
ticket counts, pending approvals, tickets stuck longer than the configured budget, and how many Pi and
OpenCode sessions were active in the last 24 hours. Everything in it is generated; do not edit it.

The timer commits locally. A push happens only when a remote exists **and** the timer is started with
`--push`; the default unit never pushes, so it cannot publish a half-written vault by accident.
Pause with `systemctl --user stop brain-sync.timer`; nothing else depends on it.

Failure of the service sends one Telegram alert through the existing `t3-alert@.service`, because the
unit carries `OnFailure=t3-alert@%N.service`.

## Harness lookup

Any agent in any directory can query the vault without knowing its layout:

```bash
brain status              # print 90 Meta/Status.md
brain recent 10           # newest thread notes with status and project
brain search rendang      # case-insensitive search across notes
brain thread 72b322c1     # find a thread note by id or title, print its head
brain ticket T-0001       # print a ticket note
brain path                # the vault path (for reading with a file tool)
```

`bin/brain` is a standalone script; put it on `PATH` (`ln -s ~/brain/bin/brain ~/.local/bin/brain`) or
call it by path. `BRAIN_VAULT` overrides the location, which is how another machine reads a cloned vault.
It reads Markdown only — no database, no network — so a harness that has file access can look up context
even when T3 is down.

## What the exporter reads

| Source | Path | Read |
|---|---|---|
| T3 projects, threads, runs, messages | `~/.t3/userdata/statev2.sqlite` | read-only (`mode=ro`) |
| Tickets, proofs | `~/.local/state/t3-workflow/tickets.sqlite` | read-only |
| Reports | `~/.local/state/t3-workflow/reports/` | copied |

Limits, deliberate:

- the last **200 messages** per thread and **4.000 characters** per message (truncation is marked);
- ticket proofs are truncated the same way;
- attachments and images are **not** exported (paths only);
- threads deleted or archived in T3 are skipped.

Override the sources with `T3_DB`, `T3_TICKETS_DB`, `T3_REPORTS_DIR`; filter with
`--project <name>` or cap with `--limit <n>`.

## Portability: sync versus backup

Obsidian's own documentation is explicit that **syncing is not a backup**: a sync keeps devices equal,
so a deletion or corruption propagates `[obsidian-backup]`. This vault therefore has two independent
mechanisms:

| Mechanism | What it does | When |
|---|---|---|
| Git | versioned history, diffs, rollback; works on any machine with the repo cloned | after `make sync` and after writing notes |
| Syncthing (or Obsidian Sync) | keeps devices equal without thinking about commits | continuous, optional |
| `make export` | one tar.gz snapshot for a machine that has no git access | before moving machines |

```bash
# first machine
cd ~/brain && git init && git add -A && git commit -m "brain: initial vault"
# another machine
git clone <remote> ~/brain            # or: tar xzf brain-YYYYmmdd-HHMM.tgz
```

Keep `.obsidian/workspace.json` out of git (`.gitignore` already does): it records per-device layout and
causes conflicts. `.obsidian/app.json` and plugin settings are fine to share.

## Using it in Obsidian

1. **Open folder as vault** → `~/brain`.
2. Properties are the YAML frontmatter at the top of generated notes (`type`, `thread_id`, `status`,
   `source`), so you can filter with the built-in search or Dataview if you add it.
3. Links are `[[wikilinks]]`; start from `10 Projects/<project>/<project> Index.md` or `90 Meta/Conventions.md`.
4. No plugin is required. The vault is plain Markdown; Obsidian is the reader you asked for, not a
   dependency.

## Verification

```bash
make test      # 5 tests: export shape, idempotency, manual-file protection, checker rules
make sync
make check     # must print "0 error"
```

The checker fails on a broken wikilink, a duplicate basename (Obsidian resolves by name, so duplicates
are ambiguous), and a generated note without a `type`.

## Why folders when the Obsidian skill says flat

The installed `obsidian-vault` skill recommends a flat vault with index notes. For hand-written notes
that works well. Generated content is different: one T3 project can hold dozens of threads and hundreds
of tickets, and a flat folder would make filenames collide and `git status` unreadable. The compromise:
**folders for generated zones, flat plus index notes for manual zones**, and unique basenames
everywhere so wikilinks stay unambiguous.

## Sources

- `[obsidian-backup]` <https://github.com/obsidianmd/obsidian-help/blob/master/en/Getting%20started/Back%20up%20your%20Obsidian%20files.md>
- `[obsidian-sync]` <https://github.com/obsidianmd/obsidian-help/blob/master/en/Getting%20started/Sync%20your%20notes%20across%20devices.md>
- `[obsidian-properties]` <https://github.com/obsidianmd/obsidian-help/blob/master/en/Editing%20and%20formatting/Properties.md>
- `[obsidian-links]` <https://github.com/obsidianmd/obsidian-help/blob/master/en/Linking%20notes%20and%20files/Internal%20links.md>
- `[obsidian-config]` <https://github.com/obsidianmd/obsidian-help/blob/master/en/Files%20and%20folders/Configuration%20folder.md>
- `[systemd-timer]` <https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html>
