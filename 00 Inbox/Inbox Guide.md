# Inbox

Drop quick notes here, then move them to `20 Areas/`, `30 Resources/`, or a project. Generated T3
content never lands here; it goes straight to `10 Projects/`.

External tools should not write this folder by hand. They call `brain put` with a JSON envelope
(see `docs/contract.md`); the API chooses a unique filename, adds `id`/`source`/`source_id`,
takes the writer lock, writes atomically and runs the checker. `00 Inbox` is the default zone;
`--zone "20 Areas"` and `--zone "30 Resources"` are also allowed.
