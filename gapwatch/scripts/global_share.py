"""The world's dark share per quarter, from ledger CSVs, weighted by country area.

    python scripts/global_share.py OUTLINES.geojson OUT.csv LEDGER.csv [LEDGER.csv ...] \
        [--column share_below_minimum|area_share_below_minimum]

Rebuilds `ledger/world/global.csv` (columns year, quarter, countries, land_km2_approx,
dark_km2_approx, share_dark, countries_at_least_25pct_dark). Later ledgers win where two
hold the same country-quarter. Each country counts with its ellipsoid area from the
outlines (Natural Earth 1:110m, as the ledgers), and a quarter counts only the
countries the ledgers hold for it. With ``--column area_share_below_minimum`` each
country's own share is weighed by the land in each grid square too (19 Dec 2026).
Country-quarter shares in, one row per quarter out: no outline or place is written.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from gapwatch import weigh


def rows(ledgers, outlines: Path, column: str) -> list[dict]:
    led = weigh.read_ledgers(ledgers)
    area = weigh.country_areas(outlines)
    out = []
    for y, q in sorted({(k[1], k[2]) for k in led}):
        codes = sorted(k[0] for k in led if k[1:] == (y, q) and k[0] in area
                       and led[k].get(column) not in (None, ""))
        land = sum(area[c] for c in codes)
        dark = sum(area[c] * float(led[(c, y, q)][column]) for c in codes)
        out.append({"year": y, "quarter": q, "countries": len(codes),
                    "land_km2_approx": round(land, -3), "dark_km2_approx": round(dark, -3),
                    "share_dark": round(dark / land, 4) if land else "",
                    "countries_at_least_25pct_dark": sum(float(led[(c, y, q)][column]) >= 0.25 for c in codes)})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("outlines", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("ledgers", type=Path, nargs="+")
    ap.add_argument("--column", default="share_below_minimum")
    a = ap.parse_args(argv)
    got = rows(a.ledgers, a.outlines, a.column)
    with a.out.open("w", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(got[0]))
        w.writeheader()
        w.writerows(got)
    print(f"{len(got)} quarters -> {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
