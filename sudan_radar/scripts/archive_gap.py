"""How much of a region did free Sentinel-1 radar image each year? (the blind spot)

Two steps, both reading Planetary Computer's copy of ESA's Sentinel-1 GRD archive:

``fetch``  saves the footprints of every GRD frame touching a box, half a year at a
           time, under local/. Footprints are swaths hundreds of kilometres wide,
           not places.
``count``  lays a grid of ``--cell`` degrees over the box and, per year, counts the
           distinct passes (track and day) over each cell. It prints the median
           passes and the share of cells with none or with fewer than ``--min-passes``,
           for the whole box and for any sub-box given with ``--region NAME=W,S,E,N``.
           Named public places (towns, from a local CSV of name,lon,lat) can be
           counted too; only the name and count are printed.

    python sudan_radar/scripts/archive_gap.py fetch --box $BOX \\
        --years 2019-2026 --out sudan_radar/local/coverage
    python sudan_radar/scripts/archive_gap.py count --box $BOX \\
        --years 2019-2026 --dir sudan_radar/local/coverage --region darfur=$DARFUR_BOX

Label for what it finds: confirmed for Planetary Computer's archive. Cross-check single
places against ASF's archive before calling a gap ESA's, as docs/radar_blind_spot.md does.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sudan_radar.guardrails import assert_public_safe  # noqa: E402
from sudan_radar.pc_rtc import STAC_SEARCH_URL, _default_transport  # noqa: E402

GRD = "sentinel-1-grd"


def _floats(text: str) -> tuple[float, ...]:
    return tuple(float(part) for part in text.split(","))


def _years(text: str) -> list[int]:
    first, _, last = text.partition("-")
    return list(range(int(first), int(last or first) + 1))


def fetch_footprints(box, start: date, end: date, *, transport=_default_transport, max_pages: int = 200) -> list[dict]:
    body = {"collections": [GRD], "bbox": list(box),
            "datetime": f"{start.isoformat()}T00:00:00Z/{end.isoformat()}T23:59:59Z", "limit": 1000}
    items = []
    for _ in range(max_pages):
        page = json.loads(transport(STAC_SEARCH_URL, json.dumps(body).encode("utf-8")))
        if "features" not in page:  # an error body, not an empty answer: never save it as zero frames
            raise RuntimeError(f"the catalogue answered without a feature list: {str(page)[:120]}")
        for feature in page["features"]:
            props = feature["properties"]
            items.append({
                "day": (props.get("datetime") or props.get("start_datetime"))[:10],
                "track": props.get("sat:relative_orbit"),
                "platform": str(props.get("platform", "")).lower(),
                "geometry": feature["geometry"],
            })
        follow = next((link for link in page.get("links", []) if link.get("rel") == "next"), None)
        if not follow or "body" not in follow:
            return items
        body = {**body, **follow["body"]}
    raise RuntimeError("too many pages; narrow the box or the dates")


def pass_counts(items: list[dict], box, cell: float) -> tuple[list[tuple[float, float]], list[int]]:
    """Centres of a regular grid over ``box`` and, per cell, how many distinct
    (day, track) passes have a footprint touching it."""

    from shapely.geometry import box as make_box, shape
    from shapely.strtree import STRtree

    west, south, east, north = box
    cells, centres = [], []
    y = south
    while y < north - 1e-9:
        x = west
        while x < east - 1e-9:
            cells.append(make_box(x, y, x + cell, y + cell))
            centres.append((x + cell / 2, y + cell / 2))
            x += cell
        y += cell
    shapes = [shape(item["geometry"]) for item in items]
    tree = STRtree(shapes) if shapes else None
    counts = []
    for square in cells:
        hits = tree.query(square, predicate="intersects") if tree is not None else []
        counts.append(len({(items[i]["day"], items[i]["track"]) for i in hits}))
    return centres, counts


def place_counts(items: list[dict], places: dict[str, tuple[float, float]]) -> dict[str, int]:
    from shapely.geometry import Point, shape

    shapes = [shape(item["geometry"]) for item in items]
    return {
        name: len({(item["day"], item["track"]) for item, footprint in zip(items, shapes) if footprint.contains(Point(lon, lat))})
        for name, (lon, lat) in places.items()
    }


def summarise(counts: list[int], *, min_passes: int) -> dict:
    if not counts:
        return {"cells": 0}
    return {
        "cells": len(counts),
        "median_passes": statistics.median(counts),
        "share_with_none": round(sum(c == 0 for c in counts) / len(counts), 3),
        f"share_under_{min_passes}": round(sum(c < min_passes for c in counts) / len(counts), 3),
    }


def _load_year(folder: Path, year: int) -> list[dict]:
    items: list[dict] = []
    for path in sorted(folder.glob(f"{GRD}_{year}_*.json")):
        saved = json.loads(path.read_text(encoding="utf-8"))
        items.extend(saved["items"] if isinstance(saved, dict) else saved)
    return items


def main(argv: list[str] | None = None, *, transport=_default_transport) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="step", required=True)
    fetch = sub.add_parser("fetch")
    fetch.add_argument("--box", type=_floats, required=True)
    fetch.add_argument("--years", type=_years, required=True)
    fetch.add_argument("--through", type=date.fromisoformat, default=None)
    fetch.add_argument("--out", type=Path, required=True)
    count = sub.add_parser("count")
    count.add_argument("--box", type=_floats, required=True)
    count.add_argument("--years", type=_years, required=True)
    count.add_argument("--dir", type=Path, required=True)
    count.add_argument("--cell", type=float, default=0.25)
    count.add_argument("--min-passes", type=int, default=6)
    count.add_argument("--region", action="append", default=[], help="NAME=W,S,E,N")
    count.add_argument("--places", type=Path, default=None, help="local CSV of name,lon,lat for public towns")
    args = parser.parse_args(argv)

    folder = args.out if args.step == "fetch" else args.dir
    if "local" not in folder.resolve().parts:
        parser.error("footprint files belong under a local/ folder")

    if args.step == "fetch":
        folder.mkdir(parents=True, exist_ok=True)
        for year in args.years:
            for half, (start, end) in enumerate(((date(year, 1, 1), date(year, 6, 30)), (date(year, 7, 1), date(year, 12, 31))), 1):
                if args.through is not None:
                    end = min(end, args.through)
                if start > end:
                    continue
                path = folder / f"{GRD}_{year}_h{half}.json"
                # Reuse a saved half-year only if it was fetched to the same end date: one
                # cut short by an earlier --through would otherwise read as missing images.
                if path.exists():
                    saved = json.loads(path.read_text(encoding="utf-8"))
                    if isinstance(saved, dict) and saved.get("through") == end.isoformat():
                        continue
                    if not isinstance(saved, dict) and args.through is None:
                        continue  # saved before 19 Dec 2026, whole half-years only
                path.write_text(json.dumps({"through": end.isoformat(),
                                            "items": fetch_footprints(args.box, start, end, transport=transport)}),
                                encoding="utf-8")
        print(json.dumps({"saved_to_local": True, "years": args.years}))
        return 0

    places = {}
    if args.places is not None:
        with args.places.open(encoding="utf-8") as handle:
            places = {row["name"]: (float(row["lon"]), float(row["lat"])) for row in csv.DictReader(handle)}
    regions = {}
    for spec in args.region:
        name, _, bounds = spec.partition("=")
        regions[name] = _floats(bounds)
    report: dict = {"source": "Sentinel-1 GRD footprints, Planetary Computer", "cell_degrees": args.cell, "by_year": {}}
    for year in args.years:
        items = _load_year(folder, year)
        centres, counts = pass_counts(items, args.box, args.cell)
        row = {
            "frames": len(items),
            "platforms": sorted({item["platform"] for item in items}),
            "box": summarise(counts, min_passes=args.min_passes),
        }
        for name, (west, south, east, north) in regions.items():
            inside = [c for (x, y), c in zip(centres, counts) if west <= x <= east and south <= y <= north]
            row[name] = summarise(inside, min_passes=args.min_passes)
        if places:
            row["places"] = place_counts(items, places)
        report["by_year"][str(year)] = row
    assert_public_safe(report)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
