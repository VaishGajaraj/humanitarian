"""Count radar scenes per region and month, to see where the study is possible at all.

Reads region outlines from a private file and writes only region names and counts:

    python sudan_radar/scripts/coverage_probe.py \
        --regions sudan_radar/local/regions.json \
        --start 2023-04-01 --end 2026-12-31 \
        --out sudan_radar/results/coverage.csv

``regions.json`` maps a region name (a state, say) to a WKT outline. Keep outlines
coarse, at state level; this is a coverage check, not a site search.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sudan_radar.guardrails import assert_public_safe  # noqa: E402
from sudan_radar.search import PRODUCTS, count_scenes  # noqa: E402


def month_starts(start: date, end: date):
    current = date(start.year, start.month, 1)
    while current <= end:
        nxt = date(current.year + (current.month == 12), current.month % 12 + 1, 1)
        yield max(current, start), min(nxt - timedelta(days=1), end)
        current = nxt


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regions", type=Path, required=True)
    parser.add_argument("--start", type=date.fromisoformat, required=True)
    parser.add_argument("--end", type=date.fromisoformat, required=True)
    parser.add_argument("--products", nargs="+", default=["s1_grd", "nisar_gcov"], choices=sorted(PRODUCTS))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)

    if "local" not in args.regions.resolve().parts:
        parser.error("--regions must point into a local/ folder")
    regions: dict[str, str] = json.loads(args.regions.read_text(encoding="utf-8"))

    rows = []
    for region, wkt in regions.items():
        for month_start, month_end in month_starts(args.start, args.end):
            row = {"region": region, "month": month_start.strftime("%Y-%m")}
            for product in args.products:
                row[product] = str(count_scenes(product, wkt, month_start, month_end))
            assert_public_safe(row)
            rows.append(row)
            print(",".join(row.values()), flush=True)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["region", "month", *args.products])
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
