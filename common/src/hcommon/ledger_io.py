"""Writing tables and provenance the same way in every study.

A published table is a CSV with a fixed column order and sort, so a rerun on the same
inputs gives the same bytes and a diff shows only real changes. Its provenance is a
JSON record beside it: what was read (URLs, sizes, hashes where kept), when, by which
code, and with which settings. Both pass the safety guard before they are written.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from .safety import assert_no_shapes


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def atomic_write_json(path: Path, value) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n")


def write_table(rows: list[dict], path: Path, fields: list[str], *, sort_key=None, check_public: bool = True) -> None:
    if check_public:
        assert_no_shapes(rows, path.name)
    ordered = sorted(rows, key=sort_key) if sort_key else list(rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="raise", lineterminator="\n")
        writer.writeheader()
        for row in ordered:
            writer.writerow({k: row.get(k, "") for k in fields})
    os.replace(tmp, path)


def read_table(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def code_version(repo: Path | None = None) -> str | None:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def provenance(*, tool: str, settings: dict, sources: list[dict], notes: list[str] | None = None,
               repo: Path | None = None, now: datetime | None = None) -> dict:
    """A provenance record. ``sources`` is a list of dicts such as
    {"name": ..., "url": ..., "licence": ..., "files": n, "bytes": n}."""

    record = {
        "tool": tool,
        "run_at": (now or datetime.now(timezone.utc)).isoformat(timespec="seconds"),
        "code_commit": code_version(repo),
        "python": platform.python_version(),
        "settings": settings,
        "sources": sources,
        "notes": notes or [],
    }
    assert_no_shapes(record, "provenance")
    return record
