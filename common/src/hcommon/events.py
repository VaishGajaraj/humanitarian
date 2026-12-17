"""Dated, located events: reading them and placing them in areas.

Moved here from ``gapwatch.exposure`` so other studies can overlay the same kind of
file (for example an open conflict-event dataset) on other grids and periods. The
file itself always stays in a git-ignored local folder; only counts leave.

Events with a vague location (a whole country or a large region) are counted apart
and left out, because their cell would be a guess.
"""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path

DAY_COLUMNS = ("date_start", "event_date", "day", "date")
LAT_COLUMNS = ("latitude", "lat")
LON_COLUMNS = ("longitude", "lon", "lng")
WEIGHT_COLUMNS = ("best", "fatalities", "deaths", "weight")
# Column, and the largest value that still names a place rather than a district or more.
# UCDP GED codebook: where_prec 1 is the place itself, 2 within 25 km of a known point,
# 3 only the district (second-order division) known; ACLED: geo_precision 1 or 2.
PRECISION_COLUMNS = (("where_prec", 3), ("geo_precision", 2))


@dataclass(frozen=True)
class Event:
    day: date
    lat: float
    lon: float
    weight: float


def _pick(header: list[str], names: tuple[str, ...]) -> str | None:
    lowered = {h.lower(): h for h in header}
    for name in names:
        if name in lowered:
            return lowered[name]
    return None


def read_events(path: Path, *, precision_columns=PRECISION_COLUMNS, keep=None) -> tuple[list[Event], dict]:
    """Events with a day, a point and a weight (deaths where the file has them, else 1).

    ``keep``, if given, is called with each raw row and drops it when it returns False
    (for example to keep one actor or one type of violence). Returns the events and a
    note of what was left out and why."""

    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        header = reader.fieldnames or []
        day_col, lat_col, lon_col = _pick(header, DAY_COLUMNS), _pick(header, LAT_COLUMNS), _pick(header, LON_COLUMNS)
        if not (day_col and lat_col and lon_col):
            raise SystemExit(f"{path.name}: needs a date, a latitude and a longitude column")
        weight_col = _pick(header, WEIGHT_COLUMNS)
        precision = next(((col, limit) for col, limit in precision_columns if _pick(header, (col,))), None)
        events, note = [], {"read": 0, "vague_location": 0, "unreadable": 0, "weight_column": weight_col}
        if keep is not None:
            note["filtered_out"] = 0
        for row in reader:
            note["read"] += 1
            if keep is not None and not keep(row):
                note["filtered_out"] += 1
                continue
            try:
                if precision and row[_pick(header, (precision[0],))] and \
                        float(row[_pick(header, (precision[0],))]) > precision[1]:
                    note["vague_location"] += 1
                    continue
                day = date.fromisoformat(row[day_col].strip()[:10])
                lat, lon = float(row[lat_col]), float(row[lon_col])
                weight = float(row[weight_col]) if weight_col and row[weight_col] not in ("", None) else 1.0
            except (ValueError, KeyError):
                note["unreadable"] += 1
                continue
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                note["unreadable"] += 1
                continue
            events.append(Event(day, lat, lon, weight))
    return events, note


def cell_of(event: Event, cell: float) -> tuple[int, int]:
    """The grid cell (global grid, see ``hcommon.grid``) that holds the event."""

    return math.floor(event.lon / cell), math.floor(event.lat / cell)


def place_in_areas(events: list[Event], outlines: dict) -> tuple[dict, int]:
    """Events grouped by the area whose outline holds them; the count outside all.
    Where outlines overlap, the first area in the dict's order wins."""

    from shapely.geometry import Point
    from shapely.strtree import STRtree

    codes = list(outlines)
    tree = STRtree([outlines[c] for c in codes])
    grouped, outside = defaultdict(list), 0
    for event in events:
        hits = tree.query(Point(event.lon, event.lat), predicate="intersects")
        if len(hits):
            grouped[codes[min(hits)]].append(event)
        else:
            outside += 1
    return grouped, outside


# The name gapwatch has always used.
place_in_countries = place_in_areas
