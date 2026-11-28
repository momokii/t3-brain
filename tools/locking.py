#!/usr/bin/env python3
"""The one advisory writer lock for the vault.

`flock` is advisory: it only excludes processes that also take the same lock. The exporter,
the watcher and the ingest API therefore all call this module; a script that writes Markdown
directly is outside the contract and can still race.
"""

from __future__ import annotations

import fcntl
import os
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


@contextmanager
def locked(vault: Path) -> Iterator[None]:
    lock_path = Path(vault) / ".brain.lock"
    descriptor = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)


__all__ = ["locked"]
