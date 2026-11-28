# AGENTS.md — brain

Rules for agents editing this vault or its tools. Read `README.md` for usage and
`RESEARCH.md` for why it is shaped this way.

## Invariants

1. **`10 Projects/` belongs to the exporter.** Files there carry `generated: true`. Never edit them by
   hand; change the source (T3 or `tools/sync_t3.py`) and re-run `make sync`.
2. **Manual notes win.** `write()` refuses to overwrite a file without `generated: true`. A manual note
   at a generated path survives every sync.
3. **Basenames must be unique.** Obsidian resolves `[[links]]` by name, so a duplicate silently points at
   the wrong note. The checker fails on duplicates.
4. **Prune only on a full sync.** With `--project`, the keep set contains one project; pruning there
   would delete the rest of the vault.
5. **No secrets.** This vault is copied and archived; tokens belong in `~/.config/…` at mode 600.
6. **Read sources read-only.** T3 and ticket databases open with `mode=ro`; never write to them.
7. **Truncation is announced.** Message and proof limits are explicit in the note, never silent.

## Before committing

```bash
make test     # 9 tests
make sync
make check    # must be 0 errors
```

Then commit one logical change. Docs are English; replies to the owner are Indonesian.
