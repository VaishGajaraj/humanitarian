"""UCDP's Georeferenced Event Dataset (GED): download once, read typed rows.

The file stays in a git-ignored local folder; only counts leave. Field meanings are from
the GED codebook: ``where_prec`` 1 is the place itself, 2 within 25 km of a known point,
3 the district, 4 the province, 5 a line or fuzzy region, 6 the country, 7 sea or air.
"""

from __future__ import annotations

import csv
import io
import zipfile
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .http import fetch, fetch_cached

GED_URL = "https://ucdp.uu.se/downloads/ged/ged{version}-csv.zip"


@dataclass(frozen=True)
class GedEvent:
    id: str
    day: date
    lat: float
    lon: float
    where_prec: int
    sources: int | None
    violence_type: int
    best: float
    country: str


def download(cache_dir: Path, version: str = "261", *, fetcher=fetch) -> Path:
    return fetch_cached(GED_URL.format(version=version), cache_dir / f"ged{version}-csv.zip", fetcher=fetcher,
                        timeout=600)


def _number(text: str):
    text = (text or "").strip()
    return float(text) if text not in ("", "NA") else None


def read(path: Path) -> tuple[list[GedEvent], dict]:
    """Every readable event in a GED zip (or plain CSV), and a note of rows skipped."""

    if path.suffix == ".zip":
        archive = zipfile.ZipFile(path)
        name = next(n for n in archive.namelist() if n.lower().endswith(".csv"))
        handle = io.TextIOWrapper(archive.open(name), encoding="utf-8", newline="")
    else:
        handle = path.open(encoding="utf-8", newline="")
    events, note = [], {"read": 0, "unreadable": 0}
    with handle:
        for row in csv.DictReader(handle):
            note["read"] += 1
            try:
                sources = _number(row.get("number_of_sources", ""))
                events.append(GedEvent(
                    id=row["id"], day=date.fromisoformat(row["date_start"][:10]),
                    lat=float(row["latitude"]), lon=float(row["longitude"]),
                    where_prec=int(float(row["where_prec"])),
                    sources=int(sources) if sources is not None and sources >= 0 else None,
                    violence_type=int(float(row["type_of_violence"])), best=float(row["best"] or 0),
                    country=row.get("country", "")))
            except (KeyError, ValueError):
                note["unreadable"] += 1
    return events, note
