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
from collections import defaultdict
from datetime import date
from pathlib import Path

from hcommon.grid import grown_bounds

from . import assess, boundaries, catalogue, coverage, ledger

# Reading and placing events is shared with the other studies; see
# common/src/hcommon/events.py.
from hcommon.events import (  # noqa: E402,F401
    DAY_COLUMNS, LAT_COLUMNS, LON_COLUMNS, PRECISION_COLUMNS, WEIGHT_COLUMNS, Event, _pick, cell_of,
    place_in_countries, read_events,
)

FIELDS = ["iso3", "year", "events", "events_dark", "share_events_dark", "weight", "weight_dark",
          "share_weight_dark"]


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
                     minimum: int | None = None, verdicts: list | None = None) -> tuple[list[dict], list[dict]]:
    """Per year: how many of the country's events, and how much of their weight, fell
    in a cell that got fewer looks than the ledger's minimum in the event's quarter.
    Searches only the cells that hold events, so a big country with a small war costs
    little. Quarters not yet ended are skipped, as in the ledger. ``minimum`` overrides
    the ledger's line (1 asks for squares or points with no pass at all; critique 44).

    ``verdicts``, if given, gets one dict per judged spot and quarter (position, looks,
    dark or not). Positions are sensitive: callers write them only under local/, so any
    later split (by actor, type of violence, month) needs no new search."""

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
        # With edge_km, search squares grown by that much, so a pass whose outline stops a
        # few km outside an event's square is fetched and the "wide" count can see it.
        search = unary_union([box(*grown_bounds(*sq.bounds, edge_km or 0.0)) for sq in squares.values()])
        items, records = ledger.year_items(search, year, archive=archive, transport=transport)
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
                    if verdicts is not None and name == "":
                        verdicts += [{"iso3": iso3, "year": year, "quarter": quarter, "lon": x, "lat": y,
                                      "looks": n, "dark": int(n < line)} for (x, y), n in zip(spots, counts)]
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


SETTINGS = ("archive", "at", "cell_degrees", "minimum", "events_file", "weight_column", "years", "edge_km", "outlines")
# What a setting meant before the run recorded it, so older parts still join newer ones.
SETTING_DEFAULTS = {"outlines": "110m"}


VERDICT_FIELDS = ["iso3", "year", "quarter", "lon", "lat", "looks", "dark"]


def write_verdicts(verdicts: list[dict], path: Path) -> None:
    """Per spot and quarter verdicts; refuses any path outside a local/ folder."""

    if "local" not in path.resolve().parts:
        raise SystemExit("--verdicts must sit in a folder named local: positions never go into git")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=VERDICT_FIELDS)
        writer.writeheader()
        writer.writerows(verdicts)


def merge_parts(folders: list[Path]) -> tuple[list[dict], dict]:
    """Join the outputs of a run split with --part into one set of rows and one meta.

    Refuses parts run with different settings, and a country that two parts both counted,
    so a merged ledger can't quietly mix two methods or count a country twice."""

    import json

    rows, metas, seen = [], [], {}
    for folder in folders:
        meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
        if metas:
            for key in SETTINGS:
                mine, first = (m.get(key, SETTING_DEFAULTS.get(key)) for m in (meta, metas[0]))
                if mine != first:
                    raise ValueError(f"{folder}: {key} is {mine!r}, but the first part has {first!r}")
        metas.append(meta)
        with (folder / "exposure.csv").open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                iso3 = row["iso3"]
                if seen.setdefault(iso3, folder) != folder:
                    raise ValueError(f"{iso3} is in both {seen[iso3]} and {folder}")
                for key in row:
                    if key == "iso3":
                        continue
                    if row[key] in ("", None):
                        row[key] = None
                    elif key.startswith("share_"):
                        row[key] = float(row[key])
                    else:
                        row[key] = int(row[key])
                rows.append(row)
    if not metas:
        raise ValueError("no parts given")
    merged = {key: metas[0].get(key) for key in SETTINGS}
    merged.update({
        "parts": [m.get("part") for m in metas],
        "ran_at": max(m.get("ran_at", "") for m in metas),
        "countries": sorted(seen),
        "search_failed": sorted({iso3 for m in metas for iso3 in m.get("search_failed", [])}),
        # These describe the whole events file, so every part reports the same numbers.
        "read": metas[0].get("read"),
        "left_out_vague_location": metas[0].get("left_out_vague_location"),
        "left_out_unreadable": metas[0].get("left_out_unreadable"),
        "outside_every_outline": metas[0].get("outside_every_outline"),
    })
    return rows, merged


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
    # Say how each event was judged: at its own point, or at the centre of its grid square.
    where = ("at the event's own position" if meta.get("at") == "point"
             else f"at the centre of the event's own {meta['cell_degrees']} degree square")
    lines = ["# Events where free radar was dark", "",
             f"Dark means fewer than {meta['minimum']} radar looks {where}, in the event's own quarter. "
             "Weight is the sum of the events file's weight column (deaths, for UCDP's best estimate). "
             "Counts only; no event or place is published.", "",
             "| Year | Countries | Events | In the dark | Weight | Weight in the dark |",
             "|---|---|---|---|---|---|"]
    for t in years:
        lines.append(f"| {t['year']} | {t['countries']} | {t['events']} | {t['events_dark'] / t['events']:.1%} | "
                     f"{t['weight']} | {t['weight_dark'] / t['weight']:.1%} |" if t["weight"] else
                     f"| {t['year']} | {t['countries']} | {t['events']} | {t['events_dark'] / t['events']:.1%} | 0 | - |")
    (out / "EXPOSURE.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out / "EXPOSURE.md"
