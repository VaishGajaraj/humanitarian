"""Split an exposure count by any column of the events file, with no new search.

    python gapwatch/scripts/exposure_split.py EVENTS VERDICTS COLUMN OUT.csv [--labels a=b,...]

EVENTS is the same local events file that `gapwatch exposure` read; VERDICTS is the file
its `--verdicts` option wrote (one row per spot and quarter, with the number of looks and
whether it was dark). Each event is matched to its spot and quarter and counted under the
value of COLUMN, for example UCDP's `type_of_violence` or `side_a`. COLUMN may also be
`quarter`, which groups by the event's own quarter (Q1 to Q4) when the file has no such column.

Both inputs stay under local/. The output holds counts per country, year and group only,
and refuses a group that names fewer than MIN_EVENTS events, so a split by actor or place
can't single out one event.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

from hcommon.events import DAY_COLUMNS, LAT_COLUMNS, LON_COLUMNS, PRECISION_COLUMNS, WEIGHT_COLUMNS, _pick

MIN_EVENTS = 5


def quarter_of(day: date) -> int:
    return (day.month - 1) // 3 + 1


def read_verdicts(path: Path) -> dict:
    out = {}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            out[(float(row["lon"]), float(row["lat"]), int(row["year"]), int(row["quarter"]))] = (row["iso3"],
                                                                                                int(row["dark"]))
    return out


def split(events_path: Path, verdicts: dict, column: str, labels: dict | None = None,
          max_precision: float | None = None) -> tuple[list[dict], dict]:
    """Counts per (iso3, year, group). Events with a vague location are skipped the same way
    the exposure count skips them; events with no verdict (other countries, years not run)
    are counted in the note, not in the rows."""

    labels = labels or {}
    groups = defaultdict(lambda: [0, 0, 0.0, 0.0])
    note = {"matched": 0, "no_verdict": 0, "vague_location": 0, "unreadable": 0}
    with events_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        header = reader.fieldnames or []
        by_quarter = column == "quarter" and column not in header
        if column not in header and not by_quarter:
            raise SystemExit(f"{events_path.name} has no column {column!r}")
        day_c, lat_c, lon_c = _pick(header, DAY_COLUMNS), _pick(header, LAT_COLUMNS), _pick(header, LON_COLUMNS)
        weight_c = _pick(header, WEIGHT_COLUMNS)
        precision = next(((c, limit) for c, limit in PRECISION_COLUMNS if _pick(header, (c,))), None)
        if precision and max_precision is not None:
            # A stricter limit than the count used, for checking whether vague places move it.
            precision = (precision[0], min(precision[1], max_precision))
        for row in reader:
            try:
                if precision and row[_pick(header, (precision[0],))] and \
                        float(row[_pick(header, (precision[0],))]) > precision[1]:
                    note["vague_location"] += 1
                    continue
                day = date.fromisoformat(row[day_c].strip()[:10])
                key = (float(row[lon_c]), float(row[lat_c]), day.year, quarter_of(day))
                weight = float(row[weight_c]) if weight_c and row[weight_c] not in ("", None) else 1.0
            except (ValueError, KeyError):
                note["unreadable"] += 1
                continue
            if key not in verdicts:
                note["no_verdict"] += 1
                continue
            note["matched"] += 1
            iso3, dark = verdicts[key]
            value = f"Q{quarter_of(day)}" if by_quarter else row[column]
            g = groups[(iso3, day.year, labels.get(value, value))]
            g[0] += 1
            g[1] += dark
            g[2] += weight
            g[3] += weight * dark
    rows = [{"iso3": k[0], "year": k[1], "group": k[2], "events": v[0], "events_dark": v[1],
             "weight": round(v[2]), "weight_dark": round(v[3])} for k, v in sorted(groups.items())]
    return rows, note


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("events", type=Path)
    ap.add_argument("verdicts", type=Path, nargs="+")
    ap.add_argument("--column", required=True)
    ap.add_argument("--labels", default="", help="value=label pairs, comma-separated, e.g. 1=state,2=non-state")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--max-precision", type=float, default=None,
                    help="keep only events at least this precise (UCDP where_prec 1 = the place itself)")
    args = ap.parse_args(argv)
    for path in [args.events, *args.verdicts]:
        if "local" not in path.resolve().parts:
            raise SystemExit(f"{path} must sit in a folder named local")
    verdicts = {}
    for path in args.verdicts:
        verdicts.update(read_verdicts(path))
    labels = dict(pair.split("=", 1) for pair in args.labels.split(",") if "=" in pair)
    rows, note = split(args.events, verdicts, args.column, labels, args.max_precision)
    small = [r for r in rows if r["events"] < MIN_EVENTS]
    kept = [r for r in rows if r["events"] >= MIN_EVENTS]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["iso3", "year", "group", "events", "events_dark", "weight",
                                                    "weight_dark"])
        writer.writeheader()
        writer.writerows(kept)
    print(f"{len(kept)} rows; {len(small)} groups under {MIN_EVENTS} events withheld; {note}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
