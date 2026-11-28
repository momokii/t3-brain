# Integration research: is the vault plug-and-play?

Research date: 2026-11-28. Scope: the `~/brain` vault, its exporter/watcher, and the question
"can another tool GET or PUSH data without knowing our internals?".

Every claim below was checked against a primary source: the official Obsidian documentation
source repository, the MCP specification, the installed POSIX manual pages, the installed
systemd manual page, the Git manual, and the CPython `os.replace` docstring. Search-engine
snippets were not used: the first two searches returned unrelated results and were discarded.

## 1. What the sources actually say

| # | Source | Verified statement | Consequence for the vault |
|---|---|---|---|
| 1 | Obsidian, *How Obsidian stores data* ([raw](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Files%20and%20folders/How%20Obsidian%20stores%20data.md)) | "Obsidian stores your notes as Markdown-formatted plain text files in a vault. A vault is a folder on your local file system." External edits are picked up: "Obsidian automatically refreshes your vault to keep up with any external changes." | A filesystem contract is legitimate; external writers do not need an Obsidian plugin. |
| 2 | Same source | `.obsidian/workspace.json` and `workspaces.json` change on every layout change; the docs suggest adding them to `.gitignore` when using Git. | Already ignored here; per-device state must not enter the data history. |
| 3 | Obsidian, *Internal links* ([raw](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Linking%20notes%20and%20files/Internal%20links.md)) | A wikilink can omit the folder; "To link to a note in a folder, include the folder path before the note name." A link to a missing note creates it. | A bare `[[name]]` carries no folder, so two identical basenames are ambiguous. Unique basenames are our contract, not an Obsidian mandate. |
| 4 | Same source | Link targets containing `# \| ^ : %% [[ ]]` may not work. | Filenames are sanitised; the API strips those characters. |
| 5 | Obsidian, *Properties* ([raw](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Editing%20and%20formatting/Properties.md)) | Properties are structured frontmatter (text, list, number, checkbox, date, tags); typing `---` at the very beginning starts them. | YAML frontmatter is the metadata interface; note identity and provenance belong there, not in filenames alone. |
| 6 | Obsidian, *Symbolic links and junctions* ([raw](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Files%20and%20folders/Symbolic%20links%20and%20junctions.md)) | "We strongly advise against using symbolic links." Symlinks can lose/corrupt data, confuse sync and create ambiguous duplicates. | The writer rejects symlinked zones and symlink targets; the checker already flags escape. |
| 7 | MCP, *Specification* ([latest](https://modelcontextprotocol.io/specification/latest)) | JSON-RPC 2.0; servers expose **tools**; hosts must keep a human in the loop for tool calls and treat tool annotations as untrusted. | If an LLM client needs direct access, `get/search/put` map cleanly to MCP tools. The CLI is the transport-neutral version; no MCP server is claimed yet. |
| 8 | MCP, *Tools* 2025-06-18 ([spec](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)) | `tools/list` advertises each tool with an `inputSchema` (JSON Schema); `tools/call` invokes it; results are content blocks; servers must declare the `tools` capability. | A stable JSON envelope and JSON-Schema-shaped documentation are the right preparation for an MCP adapter. |
| 9 | `man 2 rename` (Linux) | If the destination exists it is "atomically replaced, so that there is no point at which another process attempting to access newpath will find it missing." | Write to a temp file in the same directory, then rename over the target. |
| 10 | `man 2 fsync` (Linux) | "Calling fsync() does not necessarily ensure that the entry in the directory containing the file has also reached disk. For that an explicit fsync() on a file descriptor for the directory is also needed." | The writer fsyncs the file **and** the directory. |
| 11 | `man 2 flock` (Linux) | `flock` applies an **advisory** lock; it only excludes other processes that also use it. | The watcher and the API share `.brain.lock`; a writer that ignores it is not protected, so the contract says every writer must use the API. |
| 12 | `man 5 systemd.timer` (installed) | `Persistent=true` stores the last trigger time and fires immediately if a scheduled run was missed while the machine was off. | The 15-minute brain timer already uses this; a laptop suspend does not silently skip a sync. |
| 13 | Git, *git-commit* ([manual](https://git-scm.com/docs/git-commit)) | A pathspec after `--` limits the commit to those paths. | `brain put --commit` commits only the ingested note, never unrelated work-in-progress. |
| 14 | CPython, `os.replace` ([docs](https://docs.python.org/3/library/os.html#os.replace)) | Renames a file/directory, overwriting the destination. | The atomic primitive; no hand-rolled copy/truncate. |

A JSON Schema draft was consulted ([IETF draft](https://json-schema.org/draft/2020-12/json-schema-core))
only to keep the envelope shaped like an MCP `inputSchema`. The runtime validator is stdlib
code, not a JSON Schema implementation; the repository does not claim formal JSON Schema
validation.

## 2. Audit: what was already good

| Property | Evidence |
|---|---|
| Plain-text, tool-agnostic storage | Markdown vault, no database to migrate. |
| Generated/manual separation | `generated: true`; exporter refuses manual notes; API refuses generated notes. |
| Navigation integrity | `check_vault`: unique basenames, broken wikilinks, secrets, symlink escape. |
| Durable deletion | Archive instead of delete; `--purge` opt-in. |
| Backup | Git remote, restore-check, systemd timer with retry and failure alert. |
| Read access | `brain` CLI + filesystem; Obsidian refreshes external changes. |
| Tests | 26 before this change; exporter, checker, watcher and secret guard. |

## 3. Gaps found

1. **No PUSH interface.** A tool had to invent a filename, frontmatter and link targets, then
   hope `check` passed. No idempotency, so retries created duplicates.
2. **No machine-readable GET.** `brain search/recent` printed human text; consumers scraped it.
3. **No write lock.** The timer and a hand-written file could interleave; Git index races were
   possible.
4. **No identity/provenance.** Manual notes had no `id`, `source` or `source_id`; a tool could
   not safely update "its" note.
5. **No versioned contract.** Frontmatter fields existed by convention only.
6. **Stale conventions.** `Conventions.md` still described bare `T-0001.md`, which the export
   had already changed to `<project> T-0001.md`.

## 4. Decisions

- **One deep module, not more scripts.** `tools/vault_api.py` owns scanning, parsing, naming,
  validation, locking, atomic write, checker rollback and optional Git commit. `bin/brain` is a
  thin adapter; tests call the module directly.
- **JSON envelope, Markdown output.** Inputs are validated JSON; the vault still receives
  ordinary Markdown that Obsidian understands.
- **`source` + `source_id` is the idempotency key.** Retrying a webhook or job updates the same
  note; no duplicate storm.
- **Writable zones only.** `00 Inbox`, `20 Areas`, `30 Resources`; generated and archive zones
  are closed.
- **Explicit commit.** `--commit` / `--push` are opt-in; the watcher remains the owner of
  generated paths.
- **Shared advisory lock.** Watcher and API use `.brain.lock`; documented because `flock` alone
  cannot stop a writer that bypasses the API.
- **Fail closed.** A post-write checker error restores the previous bytes; a pre-existing vault
  error is not hidden.

## 5. Remaining limits (honest)

- **Local filesystem only.** Remote tools need SSH/Tailscale or a future MCP/HTTP adapter. The
  contract is ready for one; none is implemented or claimed.
- **No attachments.** `body` is Markdown text; binary media is out of scope.
- **Advisory locking.** A script that writes Markdown directly can still race the API.
- **Flat frontmatter.** Nested YAML maps are rejected; v1 uses scalars and string lists.
- **Last writer wins per idempotency key.** The lock serialises writes, but a later `put` with
  the same `source_id` replaces the earlier body by design.
- **Checker cost.** Every write runs a full-vault check (361 notes today); acceptable locally,
  would need an index at much larger scale.
- **Obsidian's own metadata cache** can lag external writes; its documentation provides a
  rebuild action. The files remain correct.

## 6. Verification performed with this change

```text
make test                    54 tests OK
make check                   361 notes, 0 errors
brain put (temp vault)       create + JSON result
brain put same source_id     updated same path, created=false
brain get <id> --json        structured note
brain search --json          structured hits
timer                        active, next automatic run scheduled
```

The exact commands and their latest output are recorded in the final task report; this file is
the durable research summary, not a substitute for running them.
