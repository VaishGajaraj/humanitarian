"""How often did free Sentinel-1 actually see each site, year by year?

For every event with a private footprint, this counts Sentinel-1 RTC passes on
Planetary Computer per calendar year (one per track and day, frames merged), and
prints only aggregates per event table: the median number of passes per site and how
many sites had fewer than ``--min-passes``. It answers "could radar have seen this at
all?" before anyone asks "did radar see this?".

    python sudan_radar/scripts/pc_site_coverage.py \\
        --events sudan_radar/data/events_yale_hrl_kutum_oct2024.csv \\
        --aois sudan_radar/local/aois.geojson --years 2019-2026

The catalogue is sent a box about a kilometre around each site, never the footprint.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fetch_pc_rtc import _one_per_day, _search_box  # noqa: E402
from sudan_radar.events import load_events, load_local_aois  # noqa: E402
from sudan_radar.guardrails import assert_public_safe  # noqa: E402
from sudan_radar.pc_rtc import search_rtc  # noqa: E402


def _years(text: str) -> list[int]:
    first, _, last = text.partition("-")
    return list(range(int(first), int(last or first) + 1))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--events", type=Path, nargs="+", required=True)
    parser.add_argument("--aois", type=Path, required=True)
    parser.add_argument("--years", type=_years, required=True, help="e.g. 2019-2026")
    parser.add_argument("--min-passes", type=int, default=6, help="fewer than this in a year counts as a gap")
    parser.add_argument("--through", type=date.fromisoformat, default=None, help="last date counted in the final year")
    args = parser.parse_args(argv)

    aois = load_local_aois(args.aois)
    report: dict[str, dict] = {}
    for path in args.events:
        events = [event for event in load_events(path) if event.event_id in aois]
        per_year: dict[int, list[int]] = {year: [] for year in args.years}
        for event in events:
            box = _search_box(aois[event.event_id])
            for year in args.years:
                end = date(year, 12, 31)
                if args.through is not None and end > args.through:
                    end = args.through
                passes, _ = _one_per_day(search_rtc(box, date(year, 1, 1), end))
                per_year[year].append(len(passes))
        report[path.stem] = {
            "sites": len(events),
            "by_year": {
                str(year): {
                    "median_passes": statistics.median(counts) if counts else None,
                    f"sites_under_{args.min_passes}": sum(count < args.min_passes for count in counts),
                }
                for year, counts in per_year.items()
            },
        }
    assert_public_safe(report)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
