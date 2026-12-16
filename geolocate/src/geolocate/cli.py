"""Command line: list clue kinds, or search an area for places where clues occur together.

    geolocate kinds
    geolocate search --bbox 36.10,49.93,36.40,50.06 --clue tram --clue place_of_worship \
        --radius 100 --out sites.csv
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from .features import ALL_KINDS, PHYSICAL, SIGNED, LocalFrame, kind_geometries
from .overture import BBox, fetch_area
from .search import Grid, near_masks, search, site_table


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="geolocate")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("kinds", help="list clue kinds")
    s = sub.add_parser("search", help="find every place where all the clues occur together")
    s.add_argument("--bbox", required=True, help="west,south,east,north in degrees")
    s.add_argument("--clue", action="append", required=True, choices=sorted(ALL_KINDS))
    s.add_argument("--radius", type=float, default=100.0, help="metres from the scene (default 100)")
    s.add_argument("--cell", type=float, default=50.0, help="grid cell in metres (default 50)")
    s.add_argument("--cache", default=".cache/overture", help="local cache folder")
    s.add_argument("--out", help="CSV of candidate sites (default: print a summary only)")
    a = p.parse_args(argv)

    if a.cmd == "kinds":
        print("physical:", ", ".join(PHYSICAL))
        print("signed:  ", ", ".join(SIGNED))
        return 0

    west, south, east, north = (float(v) for v in a.bbox.split(","))
    bbox = BBox(west, south, east, north)
    frame = LocalFrame(*bbox.centre)
    tables = fetch_area(bbox, Path(a.cache))
    kinds = {k: ALL_KINDS[k] for k in a.clue}
    geoms = kind_geometries(tables, frame, kinds)
    grid = Grid.over(frame, west, south, east, north, a.cell)
    result = search(near_masks(geoms, grid, a.radius), a.clue, grid)
    area_km2 = grid.size * a.cell**2 / 1e6
    print(f"{result.n_sites} candidate sites ({result.n_cells * a.cell**2 / 1e6:.2f} km2 of {area_km2:.0f} km2)")
    for k in a.clue:
        print(f"  {k}: {len(geoms[k])} features in the area")
    if a.out:
        rows = site_table(result, grid, frame)
        with open(a.out, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["site", "lon", "lat", "area_m2"])
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
