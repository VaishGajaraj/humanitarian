"""How much of an events file the exposure count can't place, by deaths as well as by events.

    python gapwatch/scripts/unplaced_deaths.py gapwatch/local/ucdp/GEDEvent_v26_1.csv \\
        --from-year 2021 --to-year 2025 --out gapwatch/ledger/conflict/unplaced.csv

`gapwatch exposure` leaves out events known only to a region or a whole country, because
their position would be a guess. A share such as "6% of deaths fell in the dark" is then a
share of the *placed* deaths. A few vague events can carry very many deaths, so the number
of events left out does not tell a reader how much is missing. This counts both, per year.

The events file stays under local/. The output holds counts per year only.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from hcommon.events import DAY_COLUMNS, PRECISION_COLUMNS, WEIGHT_COLUMNS, _pick

FIELDS = ["year", "events_placed", "deaths_placed", "events_unplaced", "deaths_unplaced", "share_deaths_unplaced"]


def count(path: Path, years: range) -> list[dict]:
    """Per year: events and deaths with a usable place, and those without one."""

    totals = {year: [0, 0.0, 0, 0.0] for year in years}
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        header = reader.fieldnames or []
        day, weight = _pick(header, DAY_COLUMNS), _pick(header, WEIGHT_COLUMNS)
        found = next(((_pick(header, (name,)), limit) for name, limit in PRECISION_COLUMNS if _pick(header, (name,))), None)
        if not (day and weight and found):
            raise SystemExit(f"{path.name}: needs a date, a deaths and a place-precision column")
        precision, limit = found
        for row in reader:
            t = totals.get(int(row[day][:4]))
            if t is None:
                continue
            # The same line as the exposure count: a blank precision counts as placed.
            at = 2 if row[precision] and float(row[precision]) > limit else 0
            t[at] += 1
            t[at + 1] += float(row[weight] or 0)
    return [{"year": year, "events_placed": a, "deaths_placed": round(b), "events_unplaced": c,
             "deaths_unplaced": round(d), "share_deaths_unplaced": round(d / (b + d), 3) if b + d else None}
            for year, (a, b, c, d) in sorted(totals.items())]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("events", type=Path)
    ap.add_argument("--from-year", type=int, required=True)
    ap.add_argument("--to-year", type=int, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    if "local" not in args.events.resolve().parts:
        raise SystemExit("the events file must sit in a folder named local")
    rows = count(args.events, range(args.from_year, args.to_year + 1))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
