"""Reusable pieces for turning ledger rows into area-weighted shares.

Any project that keeps a table of (country, year, quarter) -> share can use these:
read the ledger CSVs, take each country's area from the same outlines, and average a
column over any set of quarters, by country or for all the land together. Nothing here
fetches data; outlines come from a file the caller already has.

    from gapwatch import weigh
    rows = weigh.read_ledgers(["ledger/world/ledger.csv", "ledger/ledger.csv"])
    area = weigh.country_areas(Path("local/ne_110m_admin_0_countries.geojson"))
    weigh.land_share(rows, area, weigh.quarters(2022, 1, 2025, 1), "share_with_none")
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

COLUMNS = ("share_below_minimum", "share_with_none", "area_share_below_minimum", "area_share_with_none")


def read_ledgers(paths) -> dict:
    """{(iso3, year, quarter): row dict}, later files winning on duplicates."""
    out: dict = {}
    for path in paths:
        with open(path, newline="", encoding="utf-8") as handle:
            for r in csv.DictReader(handle):
                out[(r["iso3"], int(r["year"]), int(r["quarter"]))] = r
    return out


def country_areas(outlines: Path) -> dict:
    """km2 per ISO3 code on the WGS84 ellipsoid, first outline per code."""
    from pyproj import Geod
    from shapely.geometry import shape

    geod = Geod(ellps="WGS84")
    found: dict = {}
    for f in json.loads(Path(outlines).read_text())["features"]:
        p = f["properties"]
        for key in ("ISO_A3", "ADM0_A3"):
            code = str(p.get(key) or "").upper()
            if len(code) == 3 and code != "-99" and code not in found:
                found[code] = abs(geod.geometry_area_perimeter(shape(f["geometry"]))[0]) / 1e6
    return found


def quarters(y0: int, q0: int, y1: int, q1: int) -> list[tuple[int, int]]:
    """Every (year, quarter) from y0 Qq0 to y1 Qq1 inclusive."""
    out, y, q = [], y0, q0
    while (y, q) <= (y1, q1):
        out.append((y, q))
        y, q = (y + 1, 1) if q == 4 else (y, q + 1)
    return out


def country_mean(rows: dict, iso3: str, period, column: str) -> float | None:
    """Mean of a column over the period, or None unless every quarter is present (with a
    value: ledgers written before 19 Dec 2026 have no area_share columns)."""
    got = [float(rows[(iso3, y, q)][column]) for y, q in period
           if (iso3, y, q) in rows and rows[(iso3, y, q)].get(column) not in (None, "")]
    return sum(got) / len(got) if got and len(got) == len(period) else None


def land_share(rows: dict, area: dict, period, column: str, countries=None) -> tuple[float, float]:
    """(area-weighted share, land counted in km2) over countries complete for the period."""
    codes = countries if countries is not None else sorted({k[0] for k in rows})
    num = den = 0.0
    for code in codes:
        m = country_mean(rows, code, period, column)
        if m is None or code not in area:
            continue
        num += area[code] * m
        den += area[code]
    return (num / den if den else float("nan")), den
