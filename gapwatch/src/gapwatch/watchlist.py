"""The list of areas to watch, with what is at stake in each and where that came from."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Area:
    iso3: str
    name: str
    stake: float  # a published severity score; higher means more at stake
    stake_label: str
    stake_source: str


REQUIRED = ("iso3", "name", "stake", "stake_label", "stake_source")


def load_watchlist(path: Path) -> list[Area]:
    with path.open(encoding="utf-8") as handle:
        rows = [row for row in csv.DictReader(line for line in handle if not line.startswith("#"))]
    areas = []
    for row in rows:
        missing = [key for key in REQUIRED if not (row.get(key) or "").strip()]
        if missing:
            raise ValueError(f"watchlist row {row!r} is missing {', '.join(missing)}")
        extra = set(row) - set(REQUIRED)
        if extra:
            raise ValueError(f"watchlist rows hold only country-level fields; unexpected {sorted(extra)}")
        areas.append(Area(row["iso3"].strip().upper(), row["name"].strip(), float(row["stake"]),
                          row["stake_label"].strip(), row["stake_source"].strip()))
    return areas
