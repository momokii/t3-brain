#!/usr/bin/env python3
"""Check a vault for the mistakes that break Obsidian navigation.

Rules:
  1. Every `[[wikilink]]` must resolve to a file in the vault. Obsidian resolves a link by
     basename or by vault-relative path, with or without the `.md` extension [obsidian-links],
     so `[[Note]]`, `[[Note.md]]`, `[[Folder/Note]]` and `[[Folder/Note.md]]` all count.
     A non-Markdown file is linked by its filename, extension included.
  2. Two notes may not share a basename: Obsidian resolves links by name.
  3. A note marked `generated: true` must declare a `type`.
  4. No note outside `90 Meta/Templates` may be empty.

Warnings (do not fail the run):
  - two basenames that differ only in letter case (a synced vault may live on a
    case-insensitive filesystem, where those two notes are one file).

    python3 tools/check_vault.py --vault .
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import NamedTuple

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from frontmatter import parse_note  # noqa: E402

LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
SKIP_DIRS = {".git", ".obsidian", ".trash", "exports", "node_modules", "__pycache__"}
# Templates may hold placeholder tokens on purpose; every other note may not.
SECRET_SCAN_SKIP = {"Templates"}
SECRET = re.compile(
    r"[0-9]{8,}:[A-Za-z0-9_-]{30,}"          # bot token
    r"|ghp_[A-Za-z0-9]{20,}"                  # GitHub PAT
    r"|sk-[A-Za-z0-9]{20,}"                   # API key style
    r"|AKIA[0-9A-Z]{16}"                      # AWS key id
    r"|BEGIN [A-Z ]*PRIVATE KEY"              # key material
)


def notes(vault: Path) -> list[Path]:
    return [p for p in vault.rglob("*.md") if not (set(p.relative_to(vault).parts) & SKIP_DIRS)]


SHELLY = set("$&|;=<>(){}[]\\`")


def prose_only(text: str) -> str:
    """Drop code before looking for wikilinks: fenced, indented and inline."""
    out, fence = [], False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            fence = not fence
            continue
        if fence or line.startswith(("    ", "\t")):
            continue
        out.append(re.sub(r"`[^`\n]*`", "", line))
    return "\n".join(out)


def looks_like_link(target: str) -> bool:
    """`[[ -e "$V" ]]` is shell, not a note reference."""
    target = target.strip()
    if not target or target.startswith(("-", ":", ".")):
        return False
    return not (set(target) & SHELLY)


class LinkTargets(NamedTuple):
    """Every name a wikilink may point at, in the forms Obsidian accepts."""

    stems: set[str]          # basename without extension: [[Note]]
    paths: set[str]          # vault-relative path without extension: [[Folder/Note]]
    files: set[str]          # full filename: [[Figure 1.png]]

    def resolves(self, target: str) -> bool:
        plain = target[:-3] if target.lower().endswith(".md") else target
        if plain in self.stems or plain in self.paths or target in self.files:
            return True
        # `[[Folder/Note]]` qualifies the basename; basenames are unique, so the
        # basename alone settles it even when the folder part is stale.
        if "/" in plain and plain.rsplit("/", 1)[1] in self.stems:
            return True
        return False


def check(vault: Path) -> tuple[list[str], list[str]]:
    files = notes(vault)
    errors: list[str] = []
    warnings: list[str] = []

    names: dict[str, list[str]] = defaultdict(list)
    for path in files:
        names[path.stem].append(str(path.relative_to(vault)))
    for name, places in names.items():
        if len(places) > 1:
            errors.append(f"nama ganda '{name}': {', '.join(places)}")

    folded: dict[str, list[str]] = defaultdict(list)
    for name in names:
        folded[name.casefold()].append(name)
    for stems in folded.values():
        if len(stems) > 1:
            warnings.append(f"nama hanya beda huruf besar/kecil: {', '.join(sorted(stems))}")

    assets = [
        p for p in vault.rglob("*")
        if p.is_file() and not (set(p.relative_to(vault).parts) & SKIP_DIRS)
    ]
    known = LinkTargets(
        stems={p.stem for p in assets},
        paths={p.relative_to(vault).with_suffix("").as_posix() for p in assets},
        files={p.name for p in assets} | {p.relative_to(vault).as_posix() for p in assets},
    )

    for path in files:
        text = path.read_text(errors="replace")
        rel = str(path.relative_to(vault))
        if not (set(path.relative_to(vault).parts) & SECRET_SCAN_SKIP) and SECRET.search(text):
            errors.append(f"{rel}: kemungkinan rahasia (token/kunci) di dalam catatan")
        data, _ = parse_note(text)
        if str(data.get("generated")).lower() == "true" and not data.get("type"):
            errors.append(f"{rel}: generated tanpa 'type'")
        body = text
        if text.startswith("---\n"):
            end = text.find("\n---", 4)
            body = text[end + 4:] if end > 0 else text
        if not body.strip() and "Templates" not in path.parts:
            warnings.append(f"{rel}: catatan kosong")
        for target in LINK.findall(prose_only(body)):
            target = target.strip()
            if target.startswith(("http://", "https://")):
                continue
            if not looks_like_link(target):
                continue
            if not known.resolves(target):
                errors.append(f"{rel}: tautan rusak [[{target}]]")

    for link in vault.rglob("*"):
        if not link.is_symlink() or set(link.relative_to(vault).parts) & SKIP_DIRS:
            continue
        try:
            resolved = link.resolve(strict=True)
        except (OSError, RuntimeError):
            errors.append(f"{link.relative_to(vault)}: symlink rusak")
            continue
        if vault.resolve() not in resolved.parents and resolved != vault.resolve():
            errors.append(f"{link.relative_to(vault)}: symlink menunjuk keluar vault")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--vault", default=str(Path.home() / "brain"))
    parser.add_argument("--warnings-as-errors", action="store_true")
    args = parser.parse_args()
    vault = Path(args.vault).expanduser()
    if not vault.is_dir():
        print(f"vault tidak ada: {vault}", file=sys.stderr)
        return 2
    errors, warnings = check(vault)
    for warning in warnings:
        print(f"warn  {warning}")
    for error in errors:
        print(f"ERROR {error}")
    print(f"\n{len(notes(vault))} catatan · {len(errors)} error · {len(warnings)} peringatan")
    if errors or (args.warnings_as_errors and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
