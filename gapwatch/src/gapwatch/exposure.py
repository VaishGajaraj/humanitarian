"""How much of a list of dated, located events happened where free radar was dark.

The events come from a file that stays in the local folder, for example an open
conflict-event dataset. They are placed on the same grid as the ledger, and each one is
checked against the radar looks that its own cell got in its own quarter. Only counts
per country and year leave this module: no event, place or coordinate is written out.

Events with a vague location (a whole country or a large region) are counted apart and
left out of the shares, because their cell would be a guess.
"""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from . import assess, boundaries, catalogue, coverage, ledger

DAY_COLUMNS = ("date_start", "event_date", "day", "date")
LAT_COLUMNS = ("latitude", "lat")
LON_COLUMNS = ("longitude", "lon", "lng")
WEIGHT_COLUMNS = ("best", "fatalities", "deaths", "weight")
# Column, and the largest value that still names a place rather than a district or more.
PRECISION_COLUMNS = (("where_prec", 3), ("geo_precision", 2))

FIELDS = ["iso3", "year", "events", "events_dark", "share_events_dark", "weight", "weight_dark",
          "share_weight_dark"]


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


def read_events(path: Path) -> tuple[list[Event], dict]:
    """Events with a day, a point and a weight (deaths where the file has them, else 1).
    Returns the events and a note of what was left out and why."""

    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        header = reader.fieldnames or []
        day_col, lat_col, lon_col = _pick(header, DAY_COLUMNS), _pick(header, LAT_COLUMNS), _pick(header, LON_COLUMNS)
        if not (day_col and lat_col and lon_col):
            raise SystemExit(f"{path.name}: needs a date, a latitude and a longitude column")
        weight_col = _pick(header, WEIGHT_COLUMNS)
        precision = next(((col, limit) for col, limit in PRECISION_COLUMNS if _pick(header, (col,))), None)
        events, note = [], {"read": 0, "vague_location": 0, "unreadable": 0, "weight_column": weight_col}
        for row in reader:
            note["read"] += 1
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
    """The ledger's grid cell (same origin and size) that holds the event."""

    return math.floor(event.lon / cell), math.floor(event.lat / cell)


def place_in_countries(events: list[Event], outlines: dict) -> tuple[dict, int]:
    """Events grouped by the country whose outline holds them; the count outside all."""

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


def countries_for_part(grouped: dict, part: int, parts: int) -> list[str]:
    """The countries that part `part` of `parts` should search, balanced by event count.

    Each country goes whole to one part, so no two parts ask the archive about the same
    country. Largest first, each to the part with the fewest events so far."""

    if not 0 <= part < parts:
        raise ValueError(f"part {part} is not in 0..{parts - 1}")
    load, chosen = [0] * parts, []
    for iso3 in sorted(grouped, key=lambda code: (-len(grouped[code]), code)):
        target = load.index(min(load))
        load[target] += len(grouped[iso3])
        if target == part:
            chosen.append(iso3)
    return sorted(chosen)


EDGE_FIELDS = ["events_dark_wide", "weight_dark_wide", "events_dark_narrow", "weight_dark_narrow"]


def rows_for_country(iso3: str, events: list[Event], years, *, cell: float, transport, archive: str = "planetary",
                     today: date, edge_km: float = 0.0, at: str = "square",
                     minimum: int | None = None) -> tuple[list[dict], list[dict]]:
    """Per year: how many of the country's events, and how much of their weight, fell
    in a cell that got fewer looks than the ledger's minimum in the event's quarter.
    Searches only the cells that hold events, so a big country with a small war costs
    little. Quarters not yet ended are skipped, as in the ledger. ``minimum`` overrides
    the ledger's line (1 asks for squares or points with no pass at all; critique 44)."""

    from shapely.geometry import Point, box
    from shapely.ops import unary_union

    rows, provenance = [], []
    for year in years:
        mine = [e for e in events if e.day.year == year]
        mine = [e for e in mine if ledger.quarter_bounds(year, ledger.quarter_of(e.day.isoformat()))[1] < today]
        if not mine:
            continue
        keys = sorted({cell_of(e, cell) for e in mine})
        squares = {k: box(k[0] * cell, k[1] * cell, (k[0] + 1) * cell, (k[1] + 1) * cell) for k in keys}
        items, records = ledger.year_items(unary_union(list(squares.values())), year, archive=archive,
                                           transport=transport)
        provenance += [{"iso3": iso3, "year": year, **record} for record in records]
        # Margin 0 is the ledger itself; with edge_km, footprints grown ("wide", fewer
        # dark) and shrunk ("narrow", more dark) give the range that swath-edge
        # outlines leave open (critique 39).
        margins = {"": 0.0, "_wide": edge_km, "_narrow": -edge_km} if edge_km else {"": 0.0}
        dark_cells = {name: set() for name in margins}
        for quarter in ledger.QUARTER_MONTHS:
            start, end = ledger.quarter_bounds(year, quarter)
            in_quarter = [item for item in items if item["day"] and ledger.quarter_of(item["day"]) == quarter]
            line = minimum if minimum is not None else assess.minimum_looks((end - start).days + 1)
            if at == "point":
                # Judge each event at its own position, not at its square's centre: a
                # coastal city's square can be centred on water the radar never images
                # (critique 41). The squares still decide what to search.
                spots = sorted({(e.lon, e.lat) for e in mine if ledger.quarter_of(e.day.isoformat()) == quarter})
                probes = [Point(x, y).buffer(1e-7) for x, y in spots]
                for name, margin in margins.items():
                    counts = coverage.looks_per_cell(in_quarter, probes, margin_km=margin)
                    dark_cells[name] |= {(spot, quarter) for spot, n in zip(spots, counts) if n < line}
            else:
                for name, margin in margins.items():
                    counts = coverage.looks_per_cell(in_quarter, [squares[k] for k in keys], margin_km=margin)
                    dark_cells[name] |= {(k, quarter) for k, n in zip(keys, counts) if n < line}
        where = (lambda e: (e.lon, e.lat)) if at == "point" else (lambda e: cell_of(e, cell))
        dark = {name: [e for e in mine if (where(e), ledger.quarter_of(e.day.isoformat())) in cells_]
                for name, cells_ in dark_cells.items()}
        weight, weight_dark = sum(e.weight for e in mine), sum(e.weight for e in dark[""])
        row = {
            "iso3": iso3, "year": year, "events": len(mine), "events_dark": len(dark[""]),
            "share_events_dark": round(len(dark[""]) / len(mine), 3), "weight": round(weight),
            "weight_dark": round(weight_dark), "share_weight_dark": round(weight_dark / weight, 3) if weight else None,
        }
        for name in ("_wide", "_narrow"):
            if name in dark:
                row[f"events_dark{name}"] = len(dark[name])
                row[f"weight_dark{name}"] = round(sum(e.weight for e in dark[name]))
        rows.append(row)
    return rows, provenance


def totals(rows: list[dict]) -> list[dict]:
    """All countries together, per year."""

    by_year = defaultdict(lambda: {"events": 0, "events_dark": 0, "weight": 0, "weight_dark": 0, "countries": 0})
    for row in rows:
        t = by_year[row["year"]]
        for key in ("events", "events_dark", "weight", "weight_dark"):
            t[key] += row[key]
        t["countries"] += 1
    out = []
    for year in sorted(by_year):
        t = by_year[year]
        out.append({"year": year, **t,
                    "share_events_dark": round(t["events_dark"] / t["events"], 3) if t["events"] else None,
                    "share_weight_dark": round(t["weight_dark"] / t["weight"], 3) if t["weight"] else None})
    return out


def write(rows: list[dict], meta: dict, out: Path) -> Path:
    """Counts per country and year, totals per year, and a short markdown summary."""

    import json

    out.mkdir(parents=True, exist_ok=True)
    rows = sorted(rows, key=lambda r: (r["iso3"], r["year"]))
    with (out / "exposure.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS + (EDGE_FIELDS if rows and "weight_dark_wide" in rows[0] else []))
        writer.writeheader()
        writer.writerows(rows)
    years = totals(rows)
    with (out / "totals.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["year", "countries", "events", "events_dark", "share_events_dark",
                                                    "weight", "weight_dark", "share_weight_dark"])
        writer.writeheader()
        writer.writerows(years)
    (out / "meta.json").write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = ["# Events where free radar was dark", "",
             f"Grid {meta['cell_degrees']} degrees; dark means fewer than {meta['minimum']} radar looks in the "
             "event's own cell and quarter. Counts only; no event or place is published.", "",
             "| Year | Countries | Events | In the dark | Weight | Weight in the dark |",
             "|---|---|---|---|---|---|"]
    for t in years:
        lines.append(f"| {t['year']} | {t['countries']} | {t['events']} | {t['share_events_dark']:.0%} | "
                     f"{t['weight']} | {t['share_weight_dark']:.0%} |" if t["share_weight_dark"] is not None else
                     f"| {t['year']} | {t['countries']} | {t['events']} | {t['share_events_dark']:.0%} | 0 | - |")
    (out / "EXPOSURE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out / "EXPOSURE.md"
