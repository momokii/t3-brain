# Vault integration contract (v1)

This is the stable interface for anything outside this repository that reads from or writes to
the vault. It exists because "drop a Markdown file in the folder" is not an interface: it leaves
naming, frontmatter, collision handling, locking and validation to every caller.

The contract is deliberately small:

| Direction | Interface | Format |
|---|---|---|
| GET | filesystem + `brain get/search/recent --json` | Markdown and JSON |
| PUSH | `brain put` (JSON on stdin) | JSON envelope, Markdown note on disk |

The CLI is the process boundary. It works from shell, Python, Node, Go, systemd, a Telegram
bridge, or an MCP client; no library needs to be installed. `tools/vault_api.py` is the same
surface for Python callers.

## 1. Zones

| Folder | Writer | Contract |
|---|---|---|
| `00 Inbox/` | humans and `brain put` | default ingest zone; triage later |
| `10 Projects/` | exporter only | never write; generated notes are overwritten every sync |
| `20 Areas/`, `30 Resources/` | humans and `brain put` | durable notes; allowed for `--zone` |
| `40 Archive/` | exporter and humans | never write through the API |
| `90 Meta/` | tools only where documented | schema, status, conventions |

`brain put` refuses `10 Projects`, `40 Archive`, and `90 Meta`. Generated notes
(`generated: true`) are never overwritten, even if their `source`/`source_id` match.

## 2. Identity and frontmatter

Every note created by `brain put` carries:

```yaml
---
id: "3f1c2e4a-..."          # UUID; stable for the life of the note
type: "note"                 # lower-case slug; generated types are reserved
title: "Build cache notes"
source: "ci-tool"            # 2-80 lower-case slug: who pushed it
source_id: "run-20261128-1"  # id in the source system; idempotency key
schema_version: 1
created: "2026-11-28T10:00:00Z"
updated: "2026-11-28T10:05:00Z"
tags: ["ci", "infra"]
project: "kelanach"
url: "https://ci.example/run/1"
---
```

- `source` + `source_id` is the idempotency key. A second `put` with the same pair updates the
  same file and preserves `id` and `created`. An identical repeat is a no-op: no write, no
  `updated` bump, no commit. An update keeps the original filename even if the title changes, so
  existing links stay valid. A `put` is a full replacement of the metadata and body: send every
  field you want to keep, except `id`/`created` (preserved) and the path (stable).
- `id` may be supplied by the caller (must be a UUID) or is generated as UUIDv4.
- `extra` is an optional object of scalar fields; it may not shadow contract fields.
- Timestamps are ISO 8601 UTC. `updated` is written by the API, not by the caller.
- Flat YAML only: strings, numbers, booleans, and lists of strings. Nested maps are not part of
  v1. Bodies are Markdown and must not open a second frontmatter block.

Filename: `<sanitised title>.md`; if that basename already exists anywhere in the vault, the
API appends ` (<first 8 chars of id>)`. Basenames are unique across the whole vault, because a
bare `[[name]]` has no folder component to disambiguate it.

## 3. PUSH: `brain put`

```bash
printf '%s' '{
  "title": "Build cache notes",
  "source": "ci-tool",
  "source_id": "run-20261128-1",
  "type": "note",
  "body": "The build cache was cleared today.\n",
  "tags": ["ci", "infra"]
}' | brain put
```

Options:

| Option | Meaning |
|---|---|
| `--zone "00 Inbox"` | writable zone; default `00 Inbox` |
| `--file payload.json` | read the envelope from a file instead of stdin |
| `--commit` | `git add` + `git commit` only that note |
| `--push` | commit, then push (implies `--commit`) |

Success output is JSON:

```json
{"ok": true, "id": "3f1c2e4a-...", "created": true,
 "changed": true, "committed": false, "path": "00 Inbox/Build cache notes.md"}
```

Failure output is JSON on stdout and a non-zero exit:

```json
{"ok": false, "error": "vault menolak catatan baru: ...", "path": null}
```

Errors are intentionally machine-readable: invalid zone, unknown field, reserved type, secret,
missing link target, duplicate id, generated target, commit/push failure. A failed validation
leaves no file; a failed post-write check restores the previous bytes or removes the new file.

### What the API guarantees

1. **Validation before write.** Required fields, types, sizes, timestamps, UUIDs, allowed zones
   and reserved types are checked first.
2. **Secret rejection.** The same detector as `check_vault` runs on title, body, ids and extras.
3. **No path escape.** Symlinked zones and paths are rejected; the target must resolve inside
   the vault.
4. **One writer at a time.** `flock` on `.brain.lock` serialises `brain put` and the systemd
   watcher. The watcher holds the same lock for sync + status + commit.
5. **Atomic replace.** Write to a temporary file in the same directory, `fsync`, `os.replace`,
   then `fsync` the directory. Readers never see a half-written note.
6. **Checker gate with rollback.** After writing, the full vault checker runs; any new broken
   link, duplicate basename or secret rolls the change back.
7. **Generated notes are read-only.** `generated: true` is rejected as an update target.
8. **One note per call.** If the body links to a note that does not exist yet, the checker rolls
   the write back; create the target first. The API does not create a graph transactionally.
9. **Explicit commits.** Without `--commit` the note is written but not committed; `--push`
   commits only that path, then pushes. The watcher still owns generated paths.

## 4. GET

### Filesystem

The vault is plain Markdown in a folder; Obsidian refreshes on external changes. This is the
right interface for bulk reads, grep, backup and sync. Do not parse generated filenames to infer
identity; read the frontmatter.

### CLI

```bash
brain get 3f1c2e4a-... --json          # by id
brain get "Build cache notes" --json   # by basename
brain get <thread-id> --json           # T3 thread
brain get T-0001 --json                # ticket; ambiguous -> exit 2 + candidates
brain search "build cache" --json --limit 20
brain recent 10 --json
brain list --json                      # all notes, no bodies
brain graph --json                     # nodes, edges, unresolved links
```

`get --json` returns:

```json
{"path": "00 Inbox/Build cache notes.md", "basename": "Build cache notes",
 "frontmatter": {"type": "note", "id": "...", "...": "..."},
 "body": "The build cache was cleared today.\n"}
```

`search --json` returns an array of `{path, basename, line, snippet, frontmatter}`.
`recent --json` returns an array of the same note objects as `get`.
`list --json` returns `{path, basename, type, title, project, zone, generated, updated,
modified, size}` rows. `graph --json` returns:

```json
{"version": 1,
 "nodes": [{"id": "10 Projects/x/…", "label": "…", "type": "thread",
            "project": "x", "zone": "10 Projects", "generated": true, "degree": 3}],
 "edges": [{"source": "…", "target": "…"}],
 "unresolved": [{"target": "missing", "count": 1}],
 "stats": {"nodes": 365, "edges": 375, "unresolved": 0}}
```

Paths are relative to the vault root. The graph is undirected for display: an edge is one
resolvable wikilink, and `degree` counts both directions.

Resolution order for `get`: exact path, exact basename/id/thread id/ticket id (case-insensitive),
then a ticket suffix. The suffix rule is limited to a `T-<digits>` reference, because its only purpose is
the project-qualified ticket note (`<project> T-0001`); a plain word therefore never resolves by suffix.
More than one match is an error with candidates, never a silent pick.

## 5. Versioning

`schema_version: 1` is the current envelope. A breaking change (renamed field, different
idempotency rule) increments it and updates this document and `docs/integration-research.md`.
Additive fields do not bump it; unknown fields are rejected so a typo never lands silently.

## 6. Security and consent

- A write is a user-initiated action. The API does not poll external systems or push on its own.
- Secrets are rejected at the boundary; configuration stays in `~/.config/...` at mode 600.
- The note is committed only on `--commit`; backup/push is the caller's explicit choice.
- For an LLM client, this maps naturally to MCP tools: `tools/list` advertises a JSON-Schema
  input, `tools/call` invokes it, and the host keeps a human in the loop. The CLI is the
  transport-neutral version of the same three operations (`get`, `search`, `put`).

## 7. Why this shape

Obsidian defines a vault as a folder of Markdown and refreshes when files change externally;
properties are YAML frontmatter; links are resolved by name or path; symlinks are explicitly
discouraged. Those facts make a folder-plus-Markdown contract viable, but only if the writer
owns naming, metadata and collision rules. POSIX `rename(2)` gives readers an atomic swap;
`fsync(2)` on the directory makes it durable; `flock(2)` is advisory, so every writer must opt
in — hence the watcher and the API share `.brain.lock`.

See `docs/integration-research.md` for the exact sources and the audit that led here.
