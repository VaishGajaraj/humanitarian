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

from .api import OpenMap
from .features import ALL_KINDS, PHYSICAL, SIGNED
from .textclues import parse


def _name_label(name: str, kind: str | None) -> str:
    return f"name:{name}" + (f" ({kind})" if kind else "")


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
    m = OpenMap.fetch(west, south, east, north, a.cache)

    if a.cmd == "check":
        lon, lat = (float(v) for v in a.at.split(","))
        for label, kw in [(k, {"kind": k}) for k in a.clue] + [(f"name:{n}", {"name": n}) for n in a.name]:
            d = m.distance(lon, lat, **kw)
            print(f"  {label}: {'not on the map here' if np.isnan(d) else f'{d:.0f} m'}")
        return 0

    rows = m.search(a.clue, a.name, a.radius, a.cell, a.min_match)
    print(f"{len(rows)} candidate sites ({sum(r['area_m2'] for r in rows) / 1e6:.2f} km2)")
    for k in a.clue:
        print(f"  {k}: {len(m.geometries(k))} features in the area")
    for n in a.name:
        print(f"  name:{n}: {len(m.geometries(name=n))} features match")
    if a.out:
        with open(a.out, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["site", "lon", "lat", "area_m2"])
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
