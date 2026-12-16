"""gapwatch run: count free satellite looks over each watched area and flag the gaps.

    gapwatch run --watchlist gapwatch/data/watchlist.csv --days 90 --baseline-years 2 \\
        --local gapwatch/local --out gapwatch/local/reports

Everything per area that has a shape (outlines, footprints) stays under --local. The
report holds country codes, counts, flags and provenance only.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import assess, boundaries, catalogue, coverage, report
from .watchlist import load_watchlist


def _shift_year(day: date, years: int) -> date:
    try:
        return day.replace(year=day.year - years)
    except ValueError:  # 29 February
        return day.replace(year=day.year - years, day=28)


def assess_area(area, geometry, *, start, end, baseline_years, cell, sources, transport, max_cloud):
    """Count looks per cell for each kind of source (radar, optical) in the current window
    and in the same weeks of earlier years. Sources of the same kind are pooled, so
    Sentinel-2 and Landsat together count as optical."""

    cells = boundaries.grid_cells(geometry, cell)
    bbox = geometry.bounds
    minimum = assess.minimum_looks((end - start).days + 1)
    windows = [(0, start, end)] + [(y, _shift_year(start, y), _shift_year(end, y)) for y in baseline_years]
    current, baselines, provenance, counts_now = {}, {}, [], {}
    kinds = sorted({s.kind for s in sources}, key=["radar", "optical"].index)
    for back, ws, we in windows:
        for kind in kinds:
            pooled, used = [], []
            for source in (s for s in sources if s.kind == kind):
                if source.max_cloud is not None:
                    source = catalogue.Source(source.key, source.collection, source.kind, max_cloud)
                items, record = catalogue.search(source, bbox, ws, we, transport=transport)
                pooled += items
                used.append(source.key)
                provenance.append({"source": source.key, "window": f"{ws.isoformat()}/{we.isoformat()}", **record})
            counts = coverage.looks_per_cell(pooled, cells)
            summary = coverage.summarise(counts, minimum=minimum) | {"sources": used}
            if back == 0:
                counts_now[kind] = counts
                current[kind] = summary
            else:
                baselines.setdefault(kind, []).append(summary | {"year": ws.year})
    joint = assess.joint_blind_share(counts_now.get("radar", []), counts_now.get("optical", []), minimum)
    flags = assess.flags_for(current, baselines, joint_blind=joint)
    row = {
        "iso3": area.iso3, "name": area.name, "stake": area.stake, "stake_label": area.stake_label,
        "stake_source": area.stake_source,
        "priority": assess.priority(area.stake, current, joint),
        "current": current, "baselines": baselines, "no_free_view_share": joint,
        "flags": [{"code": f.code, "reason": f.reason} for f in flags],
        "alternatives": assess.alternatives_for(flags),
        "provenance": provenance,
    }
    return row, minimum


def main(argv: list[str] | None = None, *, transport=catalogue.default_transport, fetch_boundaries=None, today=None) -> int:
    parser = argparse.ArgumentParser(prog="gapwatch", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run")
    run.add_argument("--watchlist", type=Path, required=True)
    run.add_argument("--areas", default="", help="comma-separated ISO3 codes to run; default all")
    run.add_argument("--end", type=date.fromisoformat, default=None, help="last day of the window; default 5 days ago")
    run.add_argument("--days", type=int, default=90)
    run.add_argument("--baseline-years", type=int, default=2, help="compare with the same weeks this many years back, one window per year")
    run.add_argument("--also-year", type=int, action="append", default=[], help="an extra calendar year to compare with, e.g. 2021")
    run.add_argument("--sources", default="sentinel-1,sentinel-2", help=f"comma-separated from {', '.join(catalogue.SOURCES)}")
    run.add_argument("--max-cloud", type=float, default=30.0)
    run.add_argument("--cell", type=float, default=0.25)
    run.add_argument("--local", type=Path, required=True, help="folder for boundary caches; keep it out of git")
    run.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)

    if "local" not in args.local.resolve().parts:
        parser.error("--local must be a folder named local (it is git-ignored)")
    end = args.end or ((today or date.today()) - timedelta(days=5))
    start = end - timedelta(days=args.days - 1)
    years_back = list(range(1, args.baseline_years + 1)) + [end.year - y for y in args.also_year if end.year - y > 0]
    sources = [catalogue.SOURCES[key.strip()] for key in args.sources.split(",") if key.strip()]

    areas = load_watchlist(args.watchlist)
    wanted = {code.strip().upper() for code in args.areas.split(",") if code.strip()}
    if wanted:
        areas = [a for a in areas if a.iso3 in wanted]
    outlines = boundaries.load_countries(args.local / "ne_110m_admin_0_countries.geojson", fetch=fetch_boundaries)

    rows, skipped, minimum = [], [], assess.minimum_looks(args.days)
    for area in areas:
        geometry = outlines.get(area.iso3)
        if geometry is None:
            skipped.append(area.iso3)
            continue
        row, minimum = assess_area(area, geometry, start=start, end=end, baseline_years=sorted(set(years_back)),
                                   cell=args.cell, sources=sources, transport=transport, max_cloud=args.max_cloud)
        rows.append(row)
        print(f"{area.iso3}: {', '.join(f['code'] for f in row['flags']) or 'no flags'}", file=sys.stderr)
    rows.sort(key=lambda r: (-r["priority"], -r["stake"], r["iso3"]))

    payload = {
        "run": {"ran_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "window_start": start.isoformat(),
                "window_end": end.isoformat(), "days": args.days, "baseline_years": sorted({end.year - y for y in years_back}),
                "minimum": minimum, "max_cloud": args.max_cloud, "cell_degrees": args.cell,
                "sources": [s.key for s in sources], "skipped_no_outline": skipped},
        "areas": rows,
    }
    payload["changes"] = report.changes(rows, report.latest_previous(args.out, end.isoformat()) if args.out.exists() else None)
    json_path, md_path = report.write(payload, args.out)
    print(str(md_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
