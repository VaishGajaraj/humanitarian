"""Free radar passes over single cities, quarter by quarter, in either archive.

    python scripts/city_check.py local/cities/ne_places.geojson --country VEN --top 8 --year 2022
    python scripts/city_check.py local/cities/ne_places.geojson --names "Caracas,Rosario" --archive asf

Each city is checked in the 0.25 degree square around its listed centre, the same
square the people ledger uses. Prints the city's name, country code and pass counts
only, never its position. Natural Earth's populated places are public; the square is
not printed so the output stays at the level the ledgers publish.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "common" / "src"))

from gapwatch import catalogue, coverage, ledger  # noqa: E402


def pick(places: list[dict], names: list[str], country: str, top: int) -> list[dict]:
    wanted = {n.strip().lower() for n in names if n.strip()}
    if wanted:
        return [p for p in places if p["properties"]["name"].lower() in wanted]
    mine = [p for p in places if p["properties"]["adm0_a3"] == country]
    return sorted(mine, key=lambda p: -float(p["properties"].get("pop_max") or 0))[:top]


def square(lon: float, lat: float, cell: float = 0.25):
    from shapely.geometry import box
    x, y = math.floor(lon / cell), math.floor(lat / cell)
    return box(x * cell, y * cell, (x + 1) * cell, (y + 1) * cell)


def passes_over(items: list[dict], cell) -> list[tuple[str, str, str]]:
    """The distinct passes whose footprint covers the square's centre, as text, in
    date order. Same rule as the quarterly counts, so the two always agree."""

    from shapely.geometry import shape
    centre = cell.centroid
    found = {item["pass"] for item in items if item["day"] and shape(item["geometry"]).intersects(centre)}
    return sorted((str(day), str(platform), str(track)) for day, platform, track in found)


def main(argv: list[str] | None = None, *, transport=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("places", type=Path)
    parser.add_argument("--names", default="")
    parser.add_argument("--country", default="")
    parser.add_argument("--top", type=int, default=8)
    parser.add_argument("--year", type=int, default=2022)
    parser.add_argument("--archive", choices=["planetary", "asf"], default="planetary")
    parser.add_argument("--passes", action="store_true",
                        help="list each pass (date, satellite, orbit track) instead of quarterly counts")
    args = parser.parse_args(argv)
    places = json.loads(args.places.read_text())["features"]
    chosen = pick(places, args.names.split(","), args.country, args.top)
    search = transport or (catalogue.asf_transport if args.archive == "asf" else catalogue.default_transport)
    print("city,country,year,archive,day,platform,track" if args.passes
          else "city,country,population,year,archive,q1,q2,q3,q4")
    for place in chosen:
        lon, lat = place["geometry"]["coordinates"][:2]
        cell = square(lon, lat)
        items, _ = ledger.year_items(cell, args.year, archive=args.archive, transport=search)
        props = place["properties"]
        if args.passes:
            for row in passes_over(items, cell):
                print(f"{props['name']},{props['adm0_a3']},{args.year},{args.archive},{','.join(row)}")
            continue
        counts = []
        for quarter in ledger.QUARTER_MONTHS:
            in_quarter = [i for i in items if i["day"] and ledger.quarter_of(i["day"]) == quarter]
            counts.append(coverage.looks_per_cell(in_quarter, [cell])[0])
        print(f"{props['name']},{props['adm0_a3']},{int(float(props.get('pop_max') or 0))},{args.year},"
              f"{args.archive},{','.join(str(c) for c in counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
