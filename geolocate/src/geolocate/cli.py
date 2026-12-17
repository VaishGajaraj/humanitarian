"""Command line: list clue kinds, read clues from a caption, search an area, or check a claimed spot.

    geolocate kinds
    geolocate parse "Damage at the tram depot near School No. 12"
    geolocate search --bbox WEST,SOUTH,EAST,NORTH --clue tram --name "School No. 12" \
        --radius 150 --out sites.csv
    geolocate check --bbox WEST,SOUTH,EAST,NORTH --at LON,LAT --clue tram --name "..."
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import numpy as np
import shapely

from .features import ALL_KINDS, PHYSICAL, SIGNED, LocalFrame, kind_geometries, named_geometries
from .overture import BBox, fetch_area
from .search import Grid, near_masks, search, site_table
from .textclues import parse


def _name_label(name: str, kind: str | None) -> str:
    return f"name:{name}" + (f" ({kind})" if kind else "")


def _clue_geoms(tables, frame, kinds: list[str], names: list[str]) -> dict[str, np.ndarray]:
    geoms = kind_geometries(tables, frame, {k: ALL_KINDS[k] for k in kinds})
    for n in names:
        numbered = [k for name, k in parse(n).names if name.isdigit() and k]
        kind = numbered[0] if numbered else None
        geoms[_name_label(n, kind)] = named_geometries(tables, frame, n, kind)
    return geoms


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="geolocate")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("kinds", help="list clue kinds")
    pp = sub.add_parser("parse", help="read clue kinds and names from a written description")
    pp.add_argument("text")

    def area_args(s):
        s.add_argument("--bbox", required=True, help="west,south,east,north in degrees")
        s.add_argument("--clue", action="append", default=[], choices=sorted(ALL_KINDS))
        s.add_argument("--name", action="append", default=[], help="a name read in the footage (sign, street)")
        s.add_argument("--cache", default=".cache/overture", help="local cache folder")

    s = sub.add_parser("search", help="find every place where the clues occur together")
    area_args(s)
    s.add_argument("--radius", type=float, default=100.0, help="metres from the scene (default 100)")
    s.add_argument("--cell", type=float, default=50.0, help="grid cell in metres (default 50)")
    s.add_argument("--min-match", type=int, help="clues a place needs (default: all)")
    s.add_argument("--out", help="CSV of candidate sites (default: print a summary only)")

    c = sub.add_parser("check", help="distance from a claimed spot to the nearest feature of each clue")
    area_args(c)
    c.add_argument("--at", required=True, help="lon,lat of the claimed spot")
    a = p.parse_args(argv)

    if a.cmd == "kinds":
        print("physical:", ", ".join(PHYSICAL))
        print("signed:  ", ", ".join(SIGNED))
        return 0
    if a.cmd == "parse":
        clues = parse(a.text)
        print("kinds:", ", ".join(clues.kinds) or "-")
        print("names:", "; ".join(_name_label(n, k) for n, k in clues.names) or "-")
        return 0

    if not a.clue and not a.name:
        p.error("give at least one --clue or --name")
    west, south, east, north = (float(v) for v in a.bbox.split(","))
    bbox = BBox(west, south, east, north)
    frame = LocalFrame(*bbox.centre)
    tables = fetch_area(bbox, Path(a.cache))
    geoms = _clue_geoms(tables, frame, a.clue, a.name)
    labels = list(geoms)

    if a.cmd == "check":
        lon, lat = (float(v) for v in a.at.split(","))
        x, y = frame.to_xy(lon, lat)
        point = shapely.Point(float(x), float(y))
        for label in labels:
            g = geoms[label]
            d = float(np.min(shapely.distance(g, point))) if len(g) else float("nan")
            print(f"  {label}: {'not on the map here' if np.isnan(d) else f'{d:.0f} m'} ({len(g)} features)")
        return 0

    grid = Grid.over(frame, west, south, east, north, a.cell)
    result = search(near_masks(geoms, grid, a.radius), labels, grid, a.min_match)
    area_km2 = grid.size * a.cell**2 / 1e6
    print(f"{result.n_sites} candidate sites ({result.n_cells * a.cell**2 / 1e6:.2f} km2 of {area_km2:.0f} km2)")
    for label in labels:
        print(f"  {label}: {len(geoms[label])} features in the area")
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
