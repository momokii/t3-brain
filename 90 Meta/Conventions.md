---
type: convention
generated: false
---

# Conventions

## Zones

| Folder | Who writes | Rule |
|---|---|---|
| `00 Inbox/` | you | quick capture; empty it weekly |
| `10 Projects/` | **the exporter** | one folder per T3 project; files are generated, do not edit |
| `20 Areas/` | you | ongoing responsibilities (health, finance, infra) |
| `30 Resources/` | you | reference notes you will revisit |
| `40 Archive/` | you | finished, kept for search |
| `90 Meta/` | mixed | conventions, templates, `_sync.json` (generated) |

## Naming

- Manual notes: **Title Case**, one idea per note, e.g. `Home Lab Decisions.md`.
- Generated notes: `<date> <title> (<short id>).md` for threads, `<project> T-0001.md` for tickets,
  `Report <project> T-0001.md` for reports, `<project> Index.md` for project indexes. Ticket ids repeat
  across projects, so the project is part of the basename.
- A generated file starts with `generated: true` in its frontmatter. The exporter never overwrites a
  file without that marker, so a manual note wins over a generated one.

## Links

- Use `[[wikilinks]]`; **basenames must be unique** across the vault, because Obsidian resolves links
  by name. The exporter appends a short id to thread notes for that reason.
- `[[Note]]`, `[[Note.md]]`, `[[Folder/Note]]` and `[[Folder/Note.md]]` are equivalent; `make check`
  accepts all four, and an attachment is linked by its filename (`[[diagram.png]]`).
- Avoid the characters Obsidian treats as link syntax: `# | ^ : %% [[ ]]` — the exporter replaces them.
- Link down to details, and back up to the index: every note should be reachable from a project index.

## Frontmatter

Manual notes: `type`, plus anything useful (`status`, `project`, `tags`). Keep values atomic.
Generated notes: do not add fields — the exporter rewrites the file.

Notes written by another tool go through `brain put` and carry `id` (UUID), `type`, `title`,
`source`, `source_id`, `schema_version: 1`, `created` and `updated`. The pair `source` +
`source_id` is the idempotency key. Do not hand-write those files; see `docs/contract.md`.

## Secrets

Never store tokens, API keys, passwords or private keys here. This vault is meant to be synced and
exported; configuration lives in `~/.config/…` with mode 600.
