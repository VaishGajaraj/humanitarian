"""Did the land that went dark lose its only satellite?

    python gapwatch/scripts/which_satellite.py --areas SDN,TCD,AGO,VEN,KAZ,AUS,COL,RUS \
        --local gapwatch/local --out gapwatch/ledger/world/which_satellite.csv

Sentinel-1 flew as a pair, 1A and 1B, until 1B failed on 23 December 2021. If the failure
is why land went dark, the dark land should be land that only 1B was covering. For each
country this takes one quarter with both satellites (2021 Q3) and the same quarter two
years later with 1A alone (2023 Q3), on the ledger's grid and rule (fewer than three passes
is dark), weighed by land inside each square, and writes:

- both_2021: share dark in 2021 with both satellites
- a_alone_2021: share that would have been dark in 2021 counting only 1A
- dark_2023: share dark in 2023
- dark_2023_only_b: of the land dark in 2023, the share that 1A alone already left dark in
  2021 (it was relying on 1B)
- lost_from_a: of the land 1A alone covered in 2021, the share dark in 2023 (this part the
  failure cannot explain: 1A's own plan changed)
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gapwatch import boundaries, catalogue, coverage  # noqa: E402

FIELDS = ["iso3", "both_2021", "a_alone_2021", "dark_2023", "dark_2023_only_b", "lost_from_a"]
MINIMUM = 3


def scenes(geometry, first: date, last: date, *, transport) -> list[dict]:
    found, seen = [], set()
    for box_ in boundaries.search_boxes(geometry):
        for item in catalogue.search_split(catalogue.RADAR, box_, first, last, transport=transport)[0]:
            key = (item["pass"], json.dumps(item["geometry"], sort_keys=True))
            if key not in seen:
                seen.add(key)
                found.append(item)
    return found


def compare(before: list[dict], after: list[dict], cells: list, weights: list[float], *, lone: str = "sentinel-1a") -> dict:
    """The shares above, from the scenes of the two quarters. None where there is no land to take a share of."""

    def dark(items):
        return [n < MINIMUM for n in coverage.looks_per_cell(items, cells)]

    def share(of, among=None):
        chosen = [w for w, ok in zip(weights, among or [True] * len(weights)) if ok]
        hit = [w for w, ok, x in zip(weights, among or [True] * len(weights), of) if ok and x]
        return round(sum(hit) / sum(chosen), 3) if sum(chosen) else None

    both, alone, later = dark(before), dark([i for i in before if i["platform"] == lone]), dark(after)
    return {"both_2021": share(both), "a_alone_2021": share(alone), "dark_2023": share(later),
            "dark_2023_only_b": share(alone, later), "lost_from_a": share(later, [not d for d in alone])}


def main(argv=None, *, transport=catalogue.default_transport) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--areas", required=True, help="comma-separated ISO3 codes")
    p.add_argument("--cell", type=float, default=0.25)
    p.add_argument("--local", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args(argv)
    outlines = boundaries.load_countries(a.local / boundaries.cache_name())
    rows = []
    for iso3 in [c.strip().upper() for c in a.areas.split(",") if c.strip()]:
        geometry = outlines[iso3]
        cells = boundaries.grid_cells(geometry, a.cell)
        before = scenes(geometry, date(2021, 7, 1), date(2021, 9, 30), transport=transport)
        after = scenes(geometry, date(2023, 7, 1), date(2023, 9, 30), transport=transport)
        rows.append({"iso3": iso3, **compare(before, after, cells, coverage.cell_weights(cells, geometry))})
        print(rows[-1], flush=True)
    with a.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
