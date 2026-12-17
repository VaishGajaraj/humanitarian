"""Reusable parts for country-by-quarter coverage ledgers.

Nothing here is specific to flight tracking. Any study that counts something on a
1 degree grid and wants it per country per quarter, or wants to set two such ledgers
side by side, can import these:

    from coverage_ledger import load_squares, quarter_of, load_watchlist, join_dark

- load_squares: the 1 degree square to country table from country_squares.py
  (Natural Earth 1:50m), with each country's land area and the share of each square
  it holds.
- quarter_of: "2024-05-15" or "2024.05.15" to "2024Q2".
- load_watchlist: the 36 INFORM High or Very High crisis countries kept in
  gapwatch/data/watchlist.csv.
- join_dark: from the shared package (hcommon.compare), re-exported here.

Quarters and the ledger join come from the shared package in ../../common (hcommon);
install it with `pip install -e ./common`. The square table and the watchlist reader
stay here until a second project needs them.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from hcommon import periods
from hcommon.compare import join_dark  # noqa: F401  (re-exported for the scripts here)
from hcommon.periods import quarter_key

REPO = Path(__file__).resolve().parents[2]


def quarter_of(day: str) -> str:
    """Return the calendar quarter of a date written YYYY-MM-DD or YYYY.MM.DD, as "2024Q2"."""
    iso = day.replace(".", "-")
    return quarter_key(int(iso[:4]), periods.quarter_of(iso))


def load_squares(path: Path):
    """Read a lat0,lon0,iso3,frac,area_km2 table.

    Returns (squares, land): squares maps (lat0, lon0) to a list of
    (iso3, area_km2, frac), where frac is the share of the square's area that
    country holds; land maps iso3 to its total land area in km2.
    """
    squares: dict = defaultdict(list)
    land: dict = defaultdict(float)
    with open(path) as fh:
        for r in csv.DictReader(fh):
            a = float(r["area_km2"])
            squares[(int(r["lat0"]), int(r["lon0"]))].append((r["iso3"], a, float(r["frac"])))
            land[r["iso3"]] += a
    return squares, land


def load_watchlist(path: Path = REPO / "gapwatch/data/watchlist.csv") -> dict:
    """Return {iso3: name} for the crisis watchlist, skipping comments."""
    out = {}
    with open(path) as fh:
        for line in fh:
            if line.startswith("#") or line.startswith("iso3") or not line.strip():
                continue
            iso, name = line.split(",")[:2]
            out[iso] = name
    return out
