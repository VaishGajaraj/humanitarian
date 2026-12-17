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
- join_dark: join two country-quarter ledgers on (iso3, quarter) and mark the
  country-quarters where both are at or above a darkness threshold.

These are candidates to move into a shared package for the whole repository; until
then they live beside the flight-tracking scripts that first needed them.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from typing import Callable, Iterable

REPO = Path(__file__).resolve().parents[2]


def quarter_of(day: str) -> str:
    """Return the calendar quarter of a date written YYYY-MM-DD or YYYY.MM.DD."""
    y, m = day.replace(".", "-").split("-")[:2]
    return f"{int(y)}Q{(int(m) - 1) // 3 + 1}"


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


def join_dark(a: Iterable[dict], b: Iterable[dict],
              a_dark: Callable[[dict], float], b_dark: Callable[[dict], float],
              threshold: float = 0.25) -> list[dict]:
    """Join two country-quarter ledgers and mark where both are dark.

    a and b are rows with "iso3" and "quarter" keys (quarter as "2024Q1").
    a_dark and b_dark turn a row into a share of the country that is dark (0 to 1).
    Returns one row per country-quarter present in both, with both shares and
    dark_both set to 1 when both are at or above threshold.
    """
    bi = {(r["iso3"], r["quarter"]): r for r in b}
    out = []
    for r in a:
        k = (r["iso3"], r["quarter"])
        if k not in bi:
            continue
        da, db = a_dark(r), b_dark(bi[k])
        out.append({"iso3": k[0], "quarter": k[1], "a_dark": da, "b_dark": db,
                    "dark_both": int(da >= threshold and db >= threshold),
                    "a_row": r, "b_row": bi[k]})
    return sorted(out, key=lambda x: (x["iso3"], x["quarter"]))
