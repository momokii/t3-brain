#!/usr/bin/env python3
"""The vault's integration surface: read notes, search, and ingest new ones.

External tools should not write Markdown by hand. They call this module (directly or
through `bin/brain`), which owns the naming, frontmatter, locking, validation and
rollback rules. The interface is deliberately small:

    Vault(path).get(ref)             one note, by path, id, thread, ticket or basename
    Vault(path).search(text)         matching notes
    Vault(path).recent(limit)        newest notes
    Vault(path).put(payload)         create or update a tool-owned note

Everything else (frontmatter parsing, filename collisions, secrets, atomic replace,
the checker gate) stays inside.

Stdlib only: the API must work on a fresh machine without installing packages.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unicodedata
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from check_vault import LINK, SECRET, check as check_vault, looks_like_link, prose_only  # noqa: E402
from frontmatter import parse_note, render_frontmatter  # noqa: E402
from locking import locked  # noqa: E402

SCHEMA_VERSION = 1
SKIP_DIRS = {".git", ".obsidian", ".trash", "exports", "node_modules", "__pycache__"}
WRITE_ZONES = ("00 Inbox", "20 Areas", "30 Resources")
RESERVED_TYPES = {"thread", "ticket", "report", "project", "convention", "index", "status"}
MAX_BODY = 1_000_000
MAX_TITLE = 120
MAX_SOURCE_ID = 200
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:\d{2})?)?$")
# Qualifying suffix of a ticket note: `<project> T-0001`. Only this shape may be matched
# by suffix, so `brain get index` never resolves to `Some project Index`.
TICKET_ID = re.compile(r"t-\d+")


class VaultError(Exception):
    """A caller-visible rejection; `path` is set when a file was already written."""

    def __init__(self, message: str, path: Path | None = None) -> None:
        super().__init__(message)
        self.path = path


class AmbiguousError(VaultError):
    def __init__(self, ref: str, candidates: list[Path]) -> None:
        super().__init__(f"{ref!r} cocok dengan {len(candidates)} catatan")
        self.candidates = candidates


@dataclass(frozen=True)
class Note:
    path: Path
    frontmatter: dict[str, Any]
    body: str

    @property
    def basename(self) -> str:
        return self.path.stem

    def as_dict(self) -> dict[str, Any]:
        return {
            "path": str(self.path),
            "basename": self.basename,
            "frontmatter": self.frontmatter,
            "body": self.body,
        }


@dataclass(frozen=True)
class Hit:
    note: Note
    line: int
    snippet: str

    def as_dict(self) -> dict[str, Any]:
        return {"path": str(self.note.path), "basename": self.note.basename,
                "line": self.line, "snippet": self.snippet,
                "frontmatter": self.note.frontmatter}


@dataclass
class PutResult:
    note: Note
    created: bool
    changed: bool
    committed: bool = False

    def as_dict(self) -> dict[str, Any]:
        return {
            "path": str(self.note.path),
            "id": self.note.frontmatter.get("id"),
            "created": self.created,
            "changed": self.changed,
            "committed": self.committed,
        }


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def valid_timestamp(value: Any) -> bool:
    if not isinstance(value, str) or DATE.match(value) is None:
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


# ------------------------------------------------------------------ filesystem

def note_paths(vault: Path) -> list[Path]:
    # A symlinked note is outside the contract: the checker reports it and readers skip it.
    return sorted(p for p in vault.rglob("*.md")
                  if not (set(p.relative_to(vault).parts) & SKIP_DIRS)
                  and not p.is_symlink())


def read_note(path: Path) -> Note:
    text = path.read_text(encoding="utf-8", errors="replace")
    data, body = parse_note(text)
    return Note(path=path, frontmatter=data, body=body)


def atomic_write(path: Path, text: str) -> None:
    """Write-then-rename in the same directory, fsync file and directory."""
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp",
                                             dir=str(path.parent))
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, 0o644)
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def safe_zone(vault: Path, zone: str) -> Path:
    if zone not in WRITE_ZONES:
        raise VaultError(f"zona tulis tidak diizinkan: {zone!r}; pilih {', '.join(WRITE_ZONES)}")
    raw = vault / zone
    candidate = vault
    for piece in Path(zone).parts:
        candidate /= piece
        if candidate.is_symlink():
            raise VaultError(f"symlink tidak diizinkan di jalur tulis: {candidate}")
    target = raw.resolve()
    if target != vault and vault not in target.parents:
        raise VaultError("zona keluar dari vault")
    target.mkdir(parents=True, exist_ok=True)
    return target


def safe_filename(title: str) -> str:
    text = unicodedata.normalize("NFC", title)
    text = re.sub(r"[\x00-\x1f\x7f/\\:*?\"<>|#^\[\]]", "-", text)
    text = re.sub(r"\s+", " ", text).strip(" .-")
    text = text[:80].rstrip(" .-")
    return text or "Untitled"


def unique_basename(vault: Path, directory: Path, title: str, suffix: str) -> Path:
    existing = {p.stem.casefold() for p in note_paths(vault)}
    base = safe_filename(title)
    candidate = directory / f"{base}.md"
    if base.casefold() not in existing and not candidate.exists():
        return candidate
    candidate = directory / f"{base} ({suffix}).md"
    if candidate.stem.casefold() not in existing and not candidate.exists():
        return candidate
    raise VaultError("tidak dapat membuat nama berkas unik")


# ------------------------------------------------------------------ validation

def _text(payload: dict[str, Any], key: str, *, required: bool, limit: int) -> str:
    value = payload.get(key, "")
    if value is None:
        value = ""
    if not isinstance(value, str):
        raise VaultError(f"{key} harus string")
    value = value.strip()
    if required and not value:
        raise VaultError(f"{key} wajib diisi")
    if len(value) > limit:
        raise VaultError(f"{key} lebih dari {limit} karakter")
    if "\x00" in value:
        raise VaultError(f"{key} memuat NUL")
    return value


def validate_payload(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise VaultError("payload harus objek JSON")
    allowed = {"id", "type", "title", "source", "source_id", "body", "tags",
               "project", "url", "created", "schema_version", "extra"}
    unknown = set(payload) - allowed
    if unknown:
        raise VaultError(f"field tidak dikenal: {', '.join(sorted(unknown))}")

    title = _text(payload, "title", required=True, limit=MAX_TITLE)
    source = _text(payload, "source", required=True, limit=80)
    source_id = _text(payload, "source_id", required=True, limit=MAX_SOURCE_ID)
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{1,79}", source):
        raise VaultError("source harus slug huruf kecil/angka/._- (2-80 karakter)")
    note_type = _text(payload, "type", required=False, limit=32) or "note"
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,31}", note_type):
        raise VaultError("type harus slug huruf kecil")
    if note_type in RESERVED_TYPES:
        raise VaultError(f"type {note_type!r} dicadangkan untuk exporter")

    body = payload.get("body", "")
    if body is None:
        body = ""
    if not isinstance(body, str):
        raise VaultError("body harus string Markdown")
    if len(body.encode("utf-8")) > MAX_BODY:
        raise VaultError(f"body lebih dari {MAX_BODY} byte")
    if "\x00" in body:
        raise VaultError("body memuat NUL")
    if body.lstrip().startswith("---"):
        raise VaultError("body tidak boleh membuka frontmatter kedua")
    body = body.rstrip() + "\n" if body.strip() else ""

    tags = payload.get("tags", [])
    if tags is None:
        tags = []
    if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
        raise VaultError("tags harus daftar string")
    tags = [t.strip() for t in tags if t.strip()]
    if len(tags) > 20 or any(len(t) > 40 for t in tags) or any(
            "\n" in t or "\x00" in t for t in tags):
        raise VaultError("tags maksimal 20 item, masing-masing 40 karakter")

    try:
        note_id = str(uuid.UUID(str(payload.get("id") or uuid.uuid4())))
    except (ValueError, AttributeError, TypeError):
        raise VaultError("id harus UUID")
    created = payload.get("created") or utc_now()
    if not valid_timestamp(created):
        raise VaultError("created harus ISO 8601 (YYYY-MM-DD atau dengan waktu)")
    schema_version = payload.get("schema_version", SCHEMA_VERSION)
    if schema_version != SCHEMA_VERSION:
        raise VaultError(f"schema_version harus {SCHEMA_VERSION}")

    extra = payload.get("extra", {})
    if extra is None:
        extra = {}
    if not isinstance(extra, dict):
        raise VaultError("extra harus objek")
    if len(extra) > 20:
        raise VaultError("extra maksimal 20 field")
    clean_extra: dict[str, Any] = {}
    reserved = {"id", "type", "title", "source", "source_id", "schema_version",
                "created", "updated", "body", "tags", "project", "url",
                "generated", "thread_id", "ticket"}
    for key, value in extra.items():
        if str(key) in reserved:
            raise VaultError(f"extra.{key} menimpa field kontrak")
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,31}", str(key)):
            raise VaultError(f"nama extra tidak valid: {key!r}")
        if isinstance(value, list) or isinstance(value, dict):
            raise VaultError(f"extra.{key} harus skalar")
        if value is not None and not isinstance(value, (str, int, float, bool)):
            raise VaultError(f"extra.{key} harus skalar")
        if isinstance(value, str) and "\x00" in value:
            raise VaultError(f"extra.{key} memuat NUL")
        clean_extra[key] = value

    for name, value in [("title", title), ("source", source), ("source_id", source_id),
                        ("body", body), ("project", _text(payload, "project", required=False, limit=100)),
                        ("url", _text(payload, "url", required=False, limit=500))]:
        if SECRET.search(value):
            raise VaultError(f"kemungkinan rahasia di {name}; hapus token/kunci")
    for key, value in clean_extra.items():
        if isinstance(value, str) and SECRET.search(value):
            raise VaultError(f"kemungkinan rahasia di extra.{key}")

    return {
        "title": title, "source": source, "source_id": source_id, "type": note_type,
        "body": body, "tags": tags,
        "project": _text(payload, "project", required=False, limit=100),
        "url": _text(payload, "url", required=False, limit=500),
        "created": created, "extra": clean_extra,
        "id": str(note_id),
    }


# ------------------------------------------------------------------ the module

class Vault:
    """A deep, small interface over the Markdown vault."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path).expanduser().resolve()
        if not self.path.is_dir():
            raise VaultError(f"vault tidak ada: {self.path}")

    def notes(self) -> list[Note]:
        return [read_note(p) for p in note_paths(self.path)]

    def get(self, ref: str) -> Note:
        cleaned = ref.strip()
        if not cleaned:
            raise VaultError("referensi kosong")
        direct = Path(cleaned)
        if not direct.is_absolute():
            direct = self.path / cleaned
        try:
            resolved = direct.resolve()
        except OSError:
            resolved = direct
        if (resolved.is_file() and not direct.is_symlink() and resolved.suffix == ".md"
                and (resolved == self.path or self.path in resolved.parents)):
            return read_note(resolved)

        lowered = cleaned.casefold()
        if lowered.endswith(".md"):
            lowered = lowered[:-3]
        ticket_suffix = lowered if TICKET_ID.fullmatch(lowered) else None
        matches: list[Note] = []
        for note in self.notes():
            data = note.frontmatter
            if (note.basename.casefold() == lowered
                    or (data.get("id") and str(data["id"]).casefold() == lowered)
                    or (data.get("thread_id") and str(data["thread_id"]).casefold() == lowered)
                    or (data.get("ticket") and str(data["ticket"]).casefold() == lowered)
                    or (ticket_suffix and note.basename.split()[-1].casefold() == ticket_suffix)):
                matches.append(note)
        if not matches:
            raise VaultError(f"catatan tidak ditemukan: {cleaned!r}")
        unique = {note.path for note in matches}
        if len(unique) > 1:
            raise AmbiguousError(cleaned, sorted(unique))
        return matches[0]

    def search(self, query: str, limit: int = 20) -> list[Hit]:
        needle = query.strip().casefold()
        if not needle:
            raise VaultError("query kosong")
        hits: list[Hit] = []
        for note in self.notes():
            haystack = " ".join(str(v) for v in note.frontmatter.values())
            if needle in note.basename.casefold() or needle in haystack.casefold():
                hits.append(Hit(note, 0, str(note.frontmatter.get("title") or note.basename)))
            else:
                for number, line in enumerate((note.body or "").splitlines(), 1):
                    if needle in line.casefold():
                        hits.append(Hit(note, number, line.strip()[:200]))
                        break
            if len(hits) >= limit:
                break
        return hits

    def summaries(self) -> list[dict[str, Any]]:
        """Cheap list rows for a notes index: no body, one stat per file."""
        rows = []
        for note in self.notes():
            data = note.frontmatter
            stat = note.path.stat()
            parts = note.path.relative_to(self.path).parts
            rows.append({
                "path": note.path.relative_to(self.path).as_posix(),
                "basename": note.basename,
                "type": str(data.get("type") or "note"),
                "title": str(data.get("title") or note.basename),
                "project": str(data.get("project") or ""),
                "zone": parts[0] if len(parts) > 1 else "root",
                "generated": str(data.get("generated")).lower() == "true",
                "updated": str(data.get("updated") or ""),
                "modified": datetime.fromtimestamp(stat.st_mtime, timezone.utc)
                .replace(microsecond=0).isoformat().replace("+00:00", "Z"),
                "size": stat.st_size,
            })
        return rows

    def graph(self) -> dict[str, Any]:
        """Nodes are notes; edges are resolvable wikilinks. Code examples are not links."""
        notes = self.notes()
        by_stem: dict[str, Note] = {}
        by_path: dict[str, Note] = {}
        for note in notes:
            by_stem[note.basename.casefold()] = note
            relative = note.path.relative_to(self.path).with_suffix("").as_posix()
            by_path[relative.casefold()] = note

        edges: set[tuple[str, str]] = set()
        unresolved: dict[str, int] = {}
        for note in notes:
            source = note.path.relative_to(self.path).as_posix()
            for target in LINK.findall(prose_only(note.body)):
                target = target.strip()
                if not target or target.startswith(("http://", "https://")):
                    continue
                if not looks_like_link(target):
                    continue
                plain = target[:-3] if target.lower().endswith(".md") else target
                key = plain.casefold()
                hit = by_path.get(key)
                if hit is None and "/" in key:
                    hit = by_stem.get(key.rsplit("/", 1)[1])
                if hit is None:
                    hit = by_stem.get(key)
                if hit is None:
                    unresolved[target] = unresolved.get(target, 0) + 1
                    continue
                edges.add((source, hit.path.relative_to(self.path).as_posix()))

        nodes = []
        degree: dict[str, int] = {}
        for source, target in edges:
            degree[source] = degree.get(source, 0) + 1
            degree[target] = degree.get(target, 0) + 1
        for note in notes:
            relative = note.path.relative_to(self.path).as_posix()
            data = note.frontmatter
            nodes.append({
                "id": relative,
                "label": note.basename,
                "type": str(data.get("type") or "note"),
                "project": str(data.get("project") or ""),
                "zone": relative.split("/", 1)[0] if "/" in relative else "root",
                "generated": str(data.get("generated")).lower() == "true",
                "degree": degree.get(relative, 0),
            })
        return {
            "version": 1,
            "nodes": nodes,
            "edges": [{"source": source, "target": target}
                      for source, target in sorted(edges)],
            "unresolved": [{"target": target, "count": count}
                           for target, count in sorted(unresolved.items())],
            "stats": {"nodes": len(nodes), "edges": len(edges),
                      "unresolved": sum(unresolved.values())},
        }

    def recent(self, limit: int = 10) -> list[Note]:
        notes = [n for n in self.notes() if n.frontmatter.get("type") == "thread"]
        notes.sort(key=lambda n: (str(n.frontmatter.get("updated") or ""), n.path.name),
                   reverse=True)
        return notes[:max(0, limit)]

    def tickets(self, ticket: str) -> list[Note]:
        wanted = ticket.strip().upper()
        return [n for n in self.notes()
                if n.frontmatter.get("type") == "ticket"
                and n.basename.split()[-1].upper() == wanted]

    def put(self, payload: Any, *, zone: str = "00 Inbox",
            commit: bool = False, push: bool = False) -> PutResult:
        data = validate_payload(payload)
        with locked(self.path):
            existing = self._find_owned(data["source"], data["source_id"])
            by_id = self._find_id(data["id"])
            if by_id is not None and (existing is None or by_id.path != existing.path):
                raise VaultError("id sudah dipakai catatan lain", path=by_id.path)
            if existing is not None and existing.frontmatter.get("generated") is True:
                raise VaultError("catatan generated tidak boleh ditimpa", path=existing.path)

            if existing is not None:
                target = existing.path
                if target.is_symlink():
                    raise VaultError("catatan target adalah symlink", path=target)
                first = target.relative_to(self.path).parts[0]
                if first not in WRITE_ZONES:
                    raise VaultError(f"catatan milik zona {first!r}; tidak boleh diubah API",
                                     path=target)
                safe_zone(self.path, first)
                created = False
                previous = target.read_text(encoding="utf-8")
                old = existing.frontmatter
                data["id"] = str(old.get("id") or data["id"])
                data["created"] = str(old.get("created") or data["created"])
                # Compare without touching `updated`: a repeated identical put must be a no-op.
                data["updated"] = str(old.get("updated") or utc_now())
                text = self._render(data)
                changed = text != previous
                if changed:
                    data["updated"] = utc_now()
                    text = self._render(data)
            else:
                directory = safe_zone(self.path, zone)
                target = unique_basename(self.path, directory, data["title"], data["id"][:8])
                created = True
                changed = True
                previous = None
                data["updated"] = utc_now()
                text = self._render(data)

            if not changed:
                return PutResult(read_note(target), created=False, changed=False)

            before_errors, _ = check_vault(self.path)
            atomic_write(target, text)
            after_errors, _ = check_vault(self.path)
            new_errors = [error for error in after_errors if error not in before_errors]
            if new_errors:
                if previous is None:
                    target.unlink(missing_ok=True)
                else:
                    atomic_write(target, previous)
                raise VaultError("vault menolak catatan baru: " + "; ".join(new_errors[:3]))

            note = read_note(target)
            committed = False
            if commit or push:
                self._commit(target, data, push=push)
                committed = True
            return PutResult(note, created=created, changed=True, committed=committed)

    def _render(self, data: dict[str, Any]) -> str:
        front = {
            "id": data["id"], "type": data["type"], "title": data["title"],
            "source": data["source"], "source_id": data["source_id"],
            "schema_version": SCHEMA_VERSION, "created": data["created"],
            "updated": data["updated"], "tags": data["tags"],
            "project": data["project"], "url": data["url"],
        }
        front.update(data["extra"])
        return render_frontmatter(front) + "\n\n" + data["body"]

    def _find_owned(self, source: str, source_id: str) -> Note | None:
        matches = [n for n in self.notes()
                   if n.frontmatter.get("source") == source
                   and n.frontmatter.get("source_id") == source_id]
        if len(matches) > 1:
            raise VaultError("lebih dari satu catatan memakai source/source_id yang sama; "
                             "perbaiki manual sebelum menulis")
        return matches[0] if matches else None

    def _find_id(self, note_id: str) -> Note | None:
        matches = [n for n in self.notes() if n.frontmatter.get("id") == note_id]
        return matches[0] if matches else None

    def _commit(self, target: Path, data: dict[str, Any], *, push: bool) -> None:
        relative = str(target.relative_to(self.path))
        title = data["title"].replace("\n", " ")[:72]
        commands = [
            ["git", "-C", str(self.path), "add", "--", relative],
            ["git", "-C", str(self.path), "commit", "-m",
             f"feat(ingest): {title} [{data['source']}]", "--", relative],
        ]
        for command in commands:
            try:
                done = subprocess.run(command, capture_output=True, text=True, timeout=120)
            except (subprocess.SubprocessError, OSError) as error:
                raise VaultError(f"git gagal: {error}", path=target)
            if done.returncode != 0:
                raise VaultError(f"git gagal: {(done.stderr or done.stdout).strip()[:200]}",
                                 path=target)
        if push:
            last = ""
            for attempt, delay in enumerate((0, 3, 9), start=1):
                if delay:
                    import time
                    time.sleep(delay)
                try:
                    done = subprocess.run(["git", "-C", str(self.path), "push"],
                                          capture_output=True, text=True, timeout=180)
                except (subprocess.SubprocessError, OSError) as error:
                    last = f"push melebihi batas waktu: {error}"
                    continue
                if done.returncode == 0:
                    return
                last = (done.stderr or done.stdout).strip()[:200]
            raise VaultError(f"catatan ter-commit tetapi push gagal: {last}", path=target)


__all__ = [
    "AmbiguousError", "Hit", "Note", "PutResult", "Vault", "VaultError",
    "atomic_write", "parse_note", "render_frontmatter", "validate_payload",
]
