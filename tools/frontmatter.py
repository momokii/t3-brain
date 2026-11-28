#!/usr/bin/env python3
"""The one frontmatter parser/writer used by the exporter, the checker and the API.

Obsidian stores properties as YAML frontmatter at the very start of the file. The vault
uses a deliberately small subset: flat scalar keys and lists of scalars. Keeping one
implementation here means the checker, the exporter and the ingest API cannot disagree
about what a note's metadata says.
"""

from __future__ import annotations

import json
import re
from typing import Any

def parse_scalar(raw: str) -> Any:
    raw = raw.strip()
    if raw == "":
        return ""
    if raw.startswith('"') and raw.endswith('"'):
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return raw[1:-1]
    if raw.startswith("'") and raw.endswith("'"):
        return raw[1:-1]
    if raw.startswith("[") and raw.endswith("]"):
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return raw
    low = raw.lower()
    if low in ("true", "false"):
        return low == "true"
    if low in ("null", "~"):
        return None
    if re.fullmatch(r"-?\d+", raw):
        return int(raw)
    if re.fullmatch(r"-?\d+\.\d+", raw):
        return float(raw)
    return raw


def parse_note(text: str) -> tuple[dict[str, Any], str]:
    """Return (frontmatter, body). Nested YAML maps are outside this contract."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---", 4)
    if end < 0:
        return {}, text
    data: dict[str, Any] = {}
    current: str | None = None
    for line in text[4:end].splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") and current:
            if not isinstance(data.get(current), list):
                data[current] = []
            data[current].append(parse_scalar(stripped[2:]))
            continue
        key, separator, value = line.partition(":")
        if not separator:
            continue
        current = key.strip()
        if not current:
            continue
        data[current] = parse_scalar(value) if value.strip() else []
    return data, text[end + 4:].lstrip("\n")


def render_frontmatter(data: dict[str, Any]) -> str:
    keys = list(data)  # preserve the caller's order: the exporter and API each build their own
    lines = ["---"]
    for key in keys:
        value = data[key]
        if value is None or value == "" or value == []:
            continue
        if isinstance(value, bool):
            lines.append(f"{key}: {'true' if value else 'false'}")
        elif isinstance(value, (int, float)):
            lines.append(f"{key}: {value}")
        elif isinstance(value, list):
            lines.append(f"{key}: {json.dumps(value, ensure_ascii=False)}")
        else:
            lines.append(f"{key}: {json.dumps(str(value), ensure_ascii=False)}")
    lines.append("---")
    return "\n".join(lines)


__all__ = ["parse_note", "parse_scalar", "render_frontmatter"]
