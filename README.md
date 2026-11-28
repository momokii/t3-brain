# t3-brain

A private, Obsidian-compatible knowledge base that **T3 Code keeps current**.

Work happens in T3 threads and t3-workflow tickets; this repository turns that work into durable Markdown
notes, links them together, and commits the result on a timer. Agents can query the same notes with a
small CLI, so context survives across threads, harnesses and machines.

```
T3 threads + tickets + reports  ──►  sync  ──►  Markdown vault  ──►  Obsidian / agents / git
```

## Contents

- [What this is](#what-this-is)
- [How it works](#how-it-works)
- [Quick start](#quick-start)
- [The vault](#the-vault)
- [Automation](#automation)
- [Agent lookup](#agent-lookup)
- [Portability and backup](#portability-and-backup)
- [Privacy and secrets](#privacy-and-secrets)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)
- [Limitations](#limitations)
- [Sources](#sources)

## What this is

| It is | It is not |
|---|---|
| a durable, searchable copy of what T3 did — threads with transcripts, tickets with proof, finished reports | a second copy of T3's database |
| plain Markdown in folders, openable as an Obsidian vault | an Obsidian plugin or a running Obsidian instance |
| generated in the background by a systemd timer, committed to git | a hosted service, a web app, or a daemon that serves requests |
| readable by any agent through `bin/brain` | a replacement for T3's own history |

The design rule: **T3 owns live state, this vault owns memory.** T3 is read-only here; nothing in this
repository writes back to it.

## How it works

```mermaid
flowchart LR
    subgraph Sources["Read-only sources"]
        T3[("T3 statev2.sqlite<br/>projects · threads · runs · messages")]
        WF[("tickets.sqlite<br/>tickets · approvals · proof")]
        RP["reports/<br/>T-xxxx.md"]
    end

    subgraph Watcher["tools/watch.py (systemd timer, 15 min)"]
        SY["sync_t3.py<br/>render notes"]
        ST["Status.md<br/>services · activity"]
        CM["git commit<br/>generated paths only"]
    end

    subgraph Vault["~/brain (this repository)"]
        PRJ["10 Projects/<br/>index · threads · tickets · reports"]
        META["90 Meta/<br/>Status · _sync.json · Conventions"]
        MAN["00 Inbox · 20 Areas<br/>30 Resources · 40 Archive"]
    end

    OUT["Obsidian vault<br/>tablet · desktop"]
    AG["Any agent<br/>bin/brain lookup"]

    T3 --> SY
    WF --> SY
    RP --> SY
    SY --> PRJ
    SY --> META
    ST --> META
    PRJ --> CM
    META --> CM
    Vault --> OUT
    Vault --> AG
    CM -->|push when a remote exists| Remote[("git remote")]
```

A sync run, end to end:

```mermaid
sequenceDiagram
    participant Timer as brain-sync.timer
    participant W as tools/watch.py
    participant DB as T3 + tickets (ro)
    participant V as vault files
    participant G as git

    Timer->>W: every 15 min (Persistent)
    W->>DB: read projects, threads, messages, tickets, reports
    W->>V: write generated notes (only when content changes)
    W->>V: write 90 Meta/Status.md, 90 Meta/_sync.json
    W->>V: archive notes whose source disappeared
    W->>G: stage 10 Projects/, Status, manifest
    alt something staged
        W->>G: commit chore(sync): <timestamp>
        W->>G: push (when enabled and a remote exists)
    else nothing changed
        W-->>Timer: no commit
    end
```

## Quick start

```bash
git clone https://github.com/momokii/t3-brain.git ~/brain   # private repository
cd ~/brain
make test          # exporter, checker, watcher, CLI and API — no network, temp databases
make sync          # pull T3 state into the vault
make check         # wikilinks, duplicate basenames, frontmatter
```

Open `~/brain` in Obsidian with **Open folder as vault**. Start at `Home.md`.

Requirements: Python 3.12 (standard library only), `git`, and a machine that runs T3 Code. No packages,
no build step.

## The vault

```
00 Inbox/            quick capture, your notes
10 Projects/         GENERATED — one folder per T3 project
  <project>/
    <project> Index.md          project index (threads + tickets)
    <date> <title> (<id>).md    one thread, with transcript
    Tickets/t3-workflow T-0001.md        ticket status, model, proof, links
    Reports/Report t3-workflow T-0001.md the report written when it finished
20 Areas/            your ongoing responsibilities
30 Resources/        your reference material
40 Archive/          finished work + notes pruned from T3
90 Meta/             Conventions, Status (generated), _sync.json (generated)
tools/               sync_t3.py · watch.py · check_vault.py · vault_api.py · frontmatter.py · locking.py
bin/brain            lookup + ingest CLI
tests/               exporter, checker, watcher, CLI and API tests (stdlib unittest)
```

Conventions that keep navigation sound:

| Rule | Why |
|---|---|
| **Every generated note has `generated: true`** | the exporter refuses to overwrite anything else, so a hand-written note can replace a generated one and survive |
| **Basenames are unique** (`<project> Index`, `<project> T-0001`, `Report <project> T-0001`, thread notes carry a short id) | Obsidian resolves links by name; duplicates silently point at the wrong note. Ticket ids repeat across projects, so the project is part of the name |
| **Folders for generated zones, flat for manual ones** | dozens of threads per project would collide in a flat folder; personal notes stay flat and linked by index |
| **Pruned notes are archived, not deleted** | a memory that mirrors deletions is not durable; `--purge` opts into a true mirror |
| **Truncation is announced** | last 200 messages per thread, 4 000 characters per message, marked in the note |
| **Links may use any form Obsidian accepts** | `[[Note]]`, `[[Note.md]]`, `[[Folder/Note]]` and `[[Folder/Note.md]]` are equivalent `[obsidian-links]`; the checker resolves all four instead of reporting a valid link as broken |
| **Line endings are normalised** | `.gitattributes` pins `eol=lf`, so an edit from a Windows or Android Obsidian install is not a whole-file diff |

### What happens when a thread settles or is deleted

| Event | Effect on the vault |
|---|---|
| **A thread settles** (`completed`/`idle` as T3 reports it) | its note is updated in place: status, `updated`, and the transcript; it stays in `10 Projects/`. Nothing is archived. If a linked ticket finished, its report is copied under `Reports/`. |
| **A thread is deleted in T3** | the next full sync stops rendering it; its generated note moves to `40 Archive/10 Projects/<project>/` with `deleted_in_source: true` and `archived_at`. The ticket note stays, and its `[[thread note]]` link still resolves because the basename is unique. Project indexes and `Status` drop it. |
| **A note comes back** | its archived twin is removed, so the vault never holds a live and an archived copy of the same source. |
| **A whole project is deleted** | its index and thread notes are archived; ticket notes remain (they come from the ticket database) and their links still resolve. Reports whose ticket row vanished fall back to the `t3-workflow` project. |
| **The T3 database is missing or locked** | pruning is skipped entirely — a missing source is never read as "everything was deleted"; `Status` says the source is unavailable instead of failing the run |
| **There are more threads than `--limit`** | the older notes are kept as they are, not refreshed and not archived; the limit controls rendering, not deletion. |
| **You delete a generated note by hand** | it is recreated on the next sync while its source exists. A manual note at the same path is never overwritten. |

Pruning runs only on a full sync, never with `--project`.

Frontmatter (properties in Obsidian):

```yaml
---
type: thread          # project | thread | ticket | report | status | index
thread_id: "mcp:…"
project: "t3-workflow"
status: "completed"
settled: true         # from settledAt, or completed/idle as a fallback
settled_at: "2026-11-27T12:00:00Z"
provider: "pi"
created: "2026-11-27T…"
updated: "2026-11-27T…"
source: "t3"          # t3 | t3-workflow | brain-watch
generated: true
---
```

## Automation

```mermaid
flowchart LR
    Boot(["boot"]) --> T["brain-sync.timer"]
    T -->|every 15 min| S["brain-sync.service"]
    S --> W["tools/watch.py --commit"]
    W --> C{"generated changes?"}
    C -->|yes| G["git commit"]
    C -->|no| N["exit quietly"]
    S -.->|OnFailure| A["t3-alert@ → Telegram"]
    G --> P{"--push and remote?"}
    P -->|yes| R[("origin")]
```

```bash
systemctl --user list-timers brain-sync.timer
journalctl --user -u brain-sync -n 30
systemctl --user stop brain-sync.timer     # pause automation
make install-units                          # reinstall both units from systemd/ after an edit
```

The two unit files live in this repository (`systemd/`) so a clone can rebuild the automation; they
are installed to `~/.config/systemd/user/`. The timer uses `OnCalendar=*:0/15` rather than
`OnUnitActiveSec=15min`, because `Persistent=` — the setting that catches up on missed runs after a
suspend or power-off — is only honoured for `OnCalendar=` timers `[systemd-timer]`.

- **Scope of a commit:** only the generated paths — `10 Projects/`, `40 Archive/`, `Home.md`,
  `90 Meta/Status.md` and `90 Meta/_sync.json`. The commit names those paths explicitly, so code changes,
  manual notes and anything a human already staged stay out of it; a test proves it. `40 Archive/` is in
  the list because an archive that never reaches the remote is not an archive.
- **Stable output:** `Status.md` and the manifest are rewritten only when their content changes, so a quiet
  machine produces no commits.
- **Failure:** the unit carries `OnFailure=t3-alert@%N.service`, which sends one Telegram message through the
  existing notifier credentials.
- **Verification gate:** before staging anything, the watcher runs the same checks as `make check` —
  broken wikilinks, duplicate basenames, secrets in notes, symlinks escaping the vault. Any error aborts the
  commit and fails the unit (so the alert fires); bad content never reaches the remote.
- **Push:** the unit runs with `--push`; it pushes only after a commit and retries three times with backoff. A push that still fails makes the unit fail, so the Telegram alert fires instead of the local repository silently drifting ahead of the remote. Remove `--push` for local-only commits.

`90 Meta/Status.md` is the state feed: service states, T3 thread counts, running threads with links, ticket
counts, pending approvals, tickets idle beyond the budget, and Pi/OpenCode sessions active in the last 24
hours.

## Agent lookup

Any harness, in any directory, can read the vault without knowing its layout:

```bash
brain status              # the generated Status note
brain recent 10           # newest thread notes with status and project
brain search rendang      # case-insensitive search across notes
brain thread 72b322c1     # a thread by id or title, head of the note
brain ticket T-0001       # the ticket note
brain list --json         # one row per note, for an index
brain graph --json        # nodes + resolvable wikilinks, for a graph view
brain path                # vault path, for tools that need a file
```

`bin/brain` is standalone; symlink it once:

```bash
ln -sfn ~/brain/bin/brain ~/.local/bin/brain
```

It reads Markdown only — no database, no network — so lookup works when T3 is down and on any machine with a
clone. `BRAIN_VAULT` overrides the vault location. Machine callers add `--json` to `get`, `search`,
`recent`, `list` and `graph`.

## Integration contract

A tool that wants to **GET** data reads the Markdown or calls `brain get/search/recent --json`.
A tool that wants to **PUSH** data calls `brain put` with a JSON envelope; it never writes Markdown by
hand. The API owns naming, frontmatter, idempotency (`source` + `source_id`), the writer lock, atomic
replace and the checker gate:

```bash
printf '%s' '{"title":"Build cache notes","source":"ci-tool",
  "source_id":"run-1","body":"cache cleared\n"}' | brain put
brain get <id> --json
brain search "build cache" --json
brain put --commit --push < payload.json
```

Writable zones are `00 Inbox`, `20 Areas`, `30 Resources`; generated and archive zones are closed.
`--commit` commits only that note; `--push` also pushes. The full envelope, error codes and guarantees
are in `docs/contract.md`; the sources and audit are in `docs/integration-research.md`.

## Portability and backup

Obsidian's documentation is explicit that **syncing is not a backup** `[obsidian-backup]`: a sync makes
devices equal, so a deletion propagates. This repository therefore separates three mechanisms:

| Mechanism | Role | Command |
|---|---|---|
| **Git** | history, diff, rollback; the actual backup once a remote exists | `git clone`, `git log`, `git revert` |
| **Watcher** | keeps the vault current on this machine and commits | systemd timer |
| **Export** | one snapshot for a machine with no git access | `make export` → `exports/brain-YYYYmmdd-HHMM.tgz` |
| **Device sync** (optional) | read the same vault on a tablet/phone | Syncthing or Obsidian Sync |

Restore drill (verified):

```bash
DEST=$(mktemp -d)
git clone https://github.com/momokii/t3-brain.git "$DEST/brain"
python3 "$DEST/brain/tools/check_vault.py" --vault "$DEST/brain"   # expect 0 errors
rm -rf "$DEST"
```

## Privacy and secrets

This repository is **private** because it contains transcripts, machine paths, internal project names and
code excerpts.

- No token, key or `.env` ever enters the vault; configuration lives in `~/.config/…` at mode 600.
- The watcher and `make check` scan notes for token and key patterns and fail on a hit, so a secret pasted
  into a T3 message cannot be committed automatically.
- The exporter refuses to write through a symlink, so a link inside the vault cannot redirect a write
  outside it.
- The exporter opens both databases with `mode=ro`.
- The watcher commits only generated paths, so a stray secret in a manual note cannot be swept into an
  automatic commit.
- The checker scans **every** note for a credential, not only the generated folders, so a token in
  `Home.md` or a hand-written note at the vault root also blocks the commit.
- Before publishing anything from this vault, run the same scan the review used:

```bash
grep -rIlE '[0-9]{8,}:[A-Za-z0-9_-]{30,}|BEGIN [A-Z ]*PRIVATE KEY|ghp_[A-Za-z0-9]{20,}' \
  10\ Projects 20\ Areas 30\ Resources 40\ Archive 90\ Meta Home.md
```

## Verification

```bash
make lint     # every Python module compiles
make test     # exporter, checker, watcher, CLI and API: export shape, idempotency,
              # manual-file protection, archive vs purge, filtered sync, report routing,
              # link forms, status stability, scoped commits, retry/timeout behaviour,
              # lookup, JSON contract, secret rejection, rollback, symlink zones, API commits
make sync
make check    # must print "0 error"
make export   # snapshot; extracting it and running check_vault must also be clean
make restore-check   # clone the remote and validate the clone
```

`make lint`, `make test` and `make check` also run on every push in GitHub Actions
(`.github/workflows/ci.yml`). Current state is reported at the end of `90 Meta/Status.md`; run the
commands above for the authoritative count instead of trusting a stale number here.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `make check` reports a broken link | a manual note links to a note that was renamed | fix the link or add the note |
| `make check` reports duplicate basenames | two notes share a name, which Obsidian cannot disambiguate | rename one; generated names already carry an id |
| a thread note is missing | it is older than `--limit` (300 threads by default), or deleted in T3 | `python3 tools/sync_t3.py --limit 1000`; deleted sources go to `40 Archive/` |
| a note appears twice (live + archive) | it was pruned and later reappeared in T3 | the next full sync removes the archived twin automatically; a manual copy outside sync is left alone |
| timer runs but nothing commits | no generated content changed — by design | check `journalctl --user -u brain-sync` |
| push does not happen | no remote, or the unit lacks `--push` | add a remote, then run the watcher with `--push` |
| the unit keeps failing with “push gagal setelah 3 percobaan” | the network cannot reach the remote; the commit is already local | nothing is lost — the next timer run pushes it once the link is back; the retry and the alert are the guard against silent drift |
| the unit is stuck for minutes | a hung `git` call; every call has a 120 s limit and the unit a 15 min `TimeoutStartSec` | check `journalctl --user -u brain-sync`, then the network |
| `brain: command not found` | the symlink was not created | `ln -sfn ~/brain/bin/brain ~/.local/bin/brain` |

## Limitations

- **Attachments and images are not exported**: `t3 thread send` carries text, so the vault keeps paths, not
  binaries.
- **Transcripts are truncated** (200 messages, 4 000 characters each) with an explicit marker.
- **Active threads are rewritten** as T3 updates them; that is copy, not duplication.
- **Commit history follows activity**: a busy day produces many small sync commits. A periodic squash is
  possible but not automated.
- **The vault is a mirror plus memory**, not an editor of T3 state; nothing here writes back.

## Sources

- `[obsidian-backup]` [Back up your Obsidian files](https://github.com/obsidianmd/obsidian-help/blob/master/en/Getting%20started/Back%20up%20your%20Obsidian%20files.md)
- `[obsidian-sync]` [Sync your notes across devices](https://github.com/obsidianmd/obsidian-help/blob/master/en/Getting%20started/Sync%20your%20notes%20across%20devices.md)
- `[obsidian-properties]` [Properties](https://github.com/obsidianmd/obsidian-help/blob/master/en/Editing%20and%20formatting/Properties.md)
- `[obsidian-links]` [Internal links](https://github.com/obsidianmd/obsidian-help/blob/master/en/Linking%20notes%20and%20files/Internal%20links.md)
- `[systemd-timer]` [systemd.timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html)

Design rationale and the decisions behind it: [RESEARCH.md](RESEARCH.md). Review history:
[REVIEW.md](REVIEW.md).
