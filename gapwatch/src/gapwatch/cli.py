"""gapwatch run: count free satellite looks over each watched area and flag the gaps.

    gapwatch run --watchlist gapwatch/data/watchlist.csv --days 90 --baseline-years 2 \\
        --local gapwatch/local --out gapwatch/local/reports

Everything per area that has a shape (outlines, footprints) stays under --local. The
report holds country codes, counts, flags and provenance only.
"""

from __future__ import annotations

import argparse
import http.client
import sys
import urllib.error
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import assess, boundaries, catalogue, chart, coverage, exposure, ledger, report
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


def main(argv: list[str] | None = None, *, transport=catalogue.default_transport, fetch_boundaries=None, today=None,
         asf_transport=None) -> int:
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
    led = sub.add_parser("ledger", help="walk back through past quarters and list every country that went dark on free radar")
    led.add_argument("--watchlist", type=Path, required=True)
    led.add_argument("--areas", default="", help="comma-separated ISO3 codes; default all")
    led.add_argument("--from-year", type=int, default=2019)
    led.add_argument("--to-year", type=int, default=None, help="default: this year (finished quarters only)")
    led.add_argument("--cell", type=float, default=0.25)
    led.add_argument("--local", type=Path, required=True, help="folder for boundary caches; keep it out of git")
    led.add_argument("--archive", choices=["planetary", "asf", "asf-nisar"], default="planetary",
                     help="which catalogue to count: Microsoft Planetary Computer (default), NASA's ASF, "
                          "or NISAR's L-band products at ASF")
    led.add_argument("--source", choices=sorted(catalogue.SOURCES), default="sentinel-1",
                     help="what to count: Sentinel-1 radar (default), or cloud-free Sentinel-2 or Landsat")
    led.add_argument("--shard", default="", help="K/N: run only every Nth country, starting with the Kth (for parallel jobs)")
    led.add_argument("--outlines", choices=["110m", "50m", "10m"], default="110m",
                     help="Natural Earth country outlines (110m, the ledgers so far, drops small island states; "
                          "10m keeps them, e.g. Palau, Tuvalu, Tonga)")
    led.add_argument("--out", type=Path, required=True)
    bl = sub.add_parser("blind", help="per country and quarter: where neither free radar nor cloud-free optical saw")
    bl.add_argument("--watchlist", type=Path, required=True)
    bl.add_argument("--areas", default="", help="comma-separated ISO3 codes; default all")
    bl.add_argument("--from-year", type=int, default=2019)
    bl.add_argument("--to-year", type=int, default=None)
    bl.add_argument("--cell", type=float, default=0.25)
    bl.add_argument("--local", type=Path, required=True, help="folder for boundary caches; keep it out of git")
    bl.add_argument("--out", type=Path, required=True)
    ex = sub.add_parser("exposure", help="how many dated, located events (e.g. conflict events) fell where free radar was dark")
    ex.add_argument("--events", type=Path, required=True, help="CSV of events; must sit in the local folder")
    ex.add_argument("--from-year", type=int, default=2019)
    ex.add_argument("--to-year", type=int, default=None)
    ex.add_argument("--cell", type=float, default=0.25)
    ex.add_argument("--archive", choices=["planetary", "asf"], default="planetary")
    ex.add_argument("--local", type=Path, required=True, help="folder for boundary caches; keep it out of git")
    ex.add_argument("--out", type=Path, required=True)
    ex.add_argument("--part", default="1/1", help="N/M: search only the Nth of M country groups, balanced by events")
    ex.add_argument("--edge-km", type=float, default=0.0,
                    help="also count with scene outlines grown and shrunk by this many km (swath-edge range)")
    ex.add_argument("--at", choices=["square", "point"], default="square",
                    help="judge each event at its square's centre (the ledgers so far) or at its own position")
    ex.add_argument("--areas", default="", help="comma-separated ISO3 codes; default every country with events")
    ex.add_argument("--verdicts", type=Path, default=None,
                    help="with --at point: also write each spot's looks and verdict here (must be under local/)")
    ex.add_argument("--minimum", type=int, default=None,
                    help="call a place dark below this many passes a quarter; 1 means no pass at all "
                         "(default: the ledger's minimum, one a month)")
    ex.add_argument("--outlines", choices=["110m", "50m", "10m"], default="110m",
                    help="Natural Earth country outlines to place events in (110m, the ledgers so far, drops "
                         "events on small islands and coasts; 10m is the finest)")
    em = sub.add_parser("exposure-merge", help="join the folders of an exposure run split with --part")
    em.add_argument("parts", type=Path, nargs="+", help="the --out folders of the parts")
    em.add_argument("--out", type=Path, required=True)
    pl = sub.add_parser("plan", help="count passes in ESA's published acquisition plans per country, "
                                     "optionally beside what the archive imaged in the same window")
    pl.add_argument("--plans", type=Path, required=True, help="folder of plan KML files; must sit in the local folder")
    pl.add_argument("--from", dest="first", type=date.fromisoformat, required=True)
    pl.add_argument("--to", dest="last", type=date.fromisoformat, required=True)
    pl.add_argument("--areas", default="", help="comma-separated ISO3 codes (default: every country)")
    pl.add_argument("--minimum", type=int, default=1, help="call a cell short below this many passes in the window")
    pl.add_argument("--cell", type=float, default=0.25)
    pl.add_argument("--check", action="store_true", help="also search the archive for the same window and countries")
    pl.add_argument("--local", type=Path, required=True, help="folder for boundary caches; keep it out of git")
    pl.add_argument("--out", type=Path, required=True)
    ch = sub.add_parser("chart", help="draw the one-page chart of the dark share by quarter from global.csv")
    ch.add_argument("global_csv", type=Path)
    ch.add_argument("--out", type=Path, required=True, help="the SVG to write")
    ch.add_argument("--title", default="Share of the world's land without free radar")
    ch.add_argument("--subtitle", default="Land outside Antarctica with fewer than 3 Sentinel-1 passes in a quarter")
    ch.add_argument("--source", default="Source: gapwatch ledger, Microsoft Planetary Computer catalogue")
    ch.add_argument("--band-note", default="")
    cmp_ = sub.add_parser("compare", help="list quarters where two ledgers (two archives) disagree")
    cmp_.add_argument("first", type=Path, help="ledger.csv from one archive")
    cmp_.add_argument("second", type=Path, help="ledger.csv from the other")
    cmp_.add_argument("--threshold", type=float, default=0.10)
    args = parser.parse_args(argv)

    if args.command == "chart":
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(chart.share_svg(chart.read_global(args.global_csv), title=args.title,
                                            subtitle=args.subtitle, source=args.source, band_note=args.band_note),
                            encoding="utf-8")
        print(str(args.out))
        return 0
    if args.command == "compare":
        disagreements = ledger.compare(ledger.read_csv(args.first), ledger.read_csv(args.second), threshold=args.threshold)
        for row in disagreements:
            print(f"{row['iso3']} {row['year']} Q{row['quarter']}: {row['first']} vs {row['second']} ({row['reason']})")
        print(f"{len(disagreements)} quarters disagree", file=sys.stderr)
        return 0
    if args.command == "exposure-merge":
        rows, meta = exposure.merge_parts(args.parts)
        print(str(exposure.write(rows, meta, args.out)))
        return 0
    if "local" not in args.local.resolve().parts:
        parser.error("--local must be a folder named local (it is git-ignored)")
    if args.command == "plan":
        return run_plan(args, transport=transport, fetch_boundaries=fetch_boundaries)
    if args.command == "exposure":
        return run_exposure(args, transport=transport, fetch_boundaries=fetch_boundaries, today=today or date.today(),
                            asf_transport=asf_transport)
    if args.command == "blind":
        return run_blind(args, transport=transport, fetch_boundaries=fetch_boundaries, today=today or date.today())
    if args.command == "ledger":
        return run_ledger(args, transport=transport, fetch_boundaries=fetch_boundaries, today=today or date.today(),
                          asf_transport=asf_transport)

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
    rows.sort(key=assess.sort_key)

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


def pick_shard(areas: list, shard: str) -> list:
    """'K/N' keeps every Nth area starting with the Kth (1-based); blank keeps all."""

    if not shard:
        return areas
    try:
        k, n = (int(part) for part in shard.split("/"))
    except ValueError:
        raise SystemExit(f"--shard must look like 2/6, not {shard!r}")
    if not 1 <= k <= n:
        raise SystemExit(f"--shard {shard}: K must be between 1 and N")
    return areas[k - 1::n]


def run_ledger(args, *, transport, fetch_boundaries, today, asf_transport=None) -> int:
    source = catalogue.SOURCES[args.source]
    on_asf = args.archive in ("asf", "asf-nisar")
    if on_asf and source.kind != "radar":
        raise SystemExit("ASF holds radar only; count optical with --archive planetary")
    areas = load_watchlist(args.watchlist)
    wanted = {code.strip().upper() for code in args.areas.split(",") if code.strip()}
    if wanted:
        areas = [a for a in areas if a.iso3 in wanted]
    areas = pick_shard(areas, args.shard)
    resolution = getattr(args, "outlines", "110m")
    outlines = boundaries.load_countries(args.local / boundaries.cache_name(resolution), fetch=fetch_boundaries,
                                         resolution=resolution)
    years = range(args.from_year, (args.to_year or today.year) + 1)
    saved_as = args.archive if source is catalogue.RADAR else f"{args.archive}:{source.key}"
    if resolution != "110m":
        # Cells differ with the outlines, so saved countries are kept apart by scale.
        saved_as = f"{saved_as}@{resolution}"
    rows, provenance, skipped, failed = [], [], [], []
    for area in areas:
        geometry = outlines.get(area.iso3)
        if geometry is None:
            skipped.append(area.iso3)
            continue
        saved = ledger.load_area(args.out, area.iso3, archive=saved_as, years=years, cell=args.cell, today=today)
        if saved is not None:
            area_rows, area_provenance = saved
            print(f"{area.iso3}: {len(area_rows)} quarters (saved earlier)", file=sys.stderr)
        else:
            try:
                area_rows, area_provenance = ledger.rows_for_area(
                    area, geometry, years, cell=args.cell, today=today, archive=args.archive, source=source,
                    transport=(asf_transport or catalogue.asf_transport) if on_asf else transport)
            except (urllib.error.URLError, http.client.HTTPException, TimeoutError, ConnectionError) as error:
                # An archive outage loses this one area, named in the ledger, not the whole run.
                failed.append(area.iso3)
                print(f"{area.iso3}: search failed after retries ({type(error).__name__} {getattr(error, 'code', '')}); left out", file=sys.stderr)
                continue
            ledger.save_area(args.out, area.iso3, area_rows, area_provenance, archive=saved_as, years=years,
                             cell=args.cell, today=today)
            print(f"{area.iso3}: {len(area_rows)} quarters", file=sys.stderr)
        rows += area_rows
        provenance += area_provenance
    spells = ledger.dark_spells(rows)
    meta = {"ran_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "catalogue": ("NASA Alaska Satellite Facility search API (GRD_HD, IW)" if args.archive == "asf"
                          else "NASA Alaska Satellite Facility search API (NISAR GCOV, L-band)" if args.archive == "asf-nisar"
                          else f"Microsoft Planetary Computer STAC ({source.collection}"
                               + (f", scenes up to {source.max_cloud:g}% cloud" if source.max_cloud is not None else "")
                               + (f", {source.mode} mode only" if source.mode is not None else "")
                               + ")"), "source": source.key, "cell_degrees": args.cell,
            "minimum": getattr(args, "minimum", None) or assess.minimum_looks(91), "years": [years.start, years.stop - 1],
            "outlines": resolution, "skipped_no_outline": skipped, "search_failed": failed}
    print(str(ledger.write(rows, spells, meta, provenance, args.out)))
    return 0


def run_exposure(args, *, transport, fetch_boundaries, today, asf_transport=None) -> int:
    if "local" not in args.events.resolve().parts:
        raise SystemExit("--events must sit in a folder named local: event locations never go into git")
    events, note = exposure.read_events(args.events)
    resolution = getattr(args, "outlines", "110m")
    outlines = boundaries.load_countries(args.local / boundaries.cache_name(resolution), fetch=fetch_boundaries,
                                         resolution=resolution)
    grouped, outside = exposure.place_in_countries(events, outlines)
    number, _, count = getattr(args, "part", "1/1").partition("/")
    part, parts = int(number) - 1, int(count)
    if parts > 1:
        keep = set(exposure.countries_for_part(grouped, part, parts))
        grouped = {iso3: rows for iso3, rows in grouped.items() if iso3 in keep}
    if getattr(args, "areas", ""):
        keep = {code.strip().upper() for code in args.areas.split(",") if code.strip()}
        grouped = {iso3: rows for iso3, rows in grouped.items() if iso3 in keep}
    verdicts = [] if getattr(args, "verdicts", None) else None
    if verdicts is not None and getattr(args, "at", "square") != "point":
        raise SystemExit("--verdicts needs --at point")
    if verdicts is not None and "local" not in args.verdicts.resolve().parts:
        raise SystemExit("--verdicts must sit in a folder named local: positions never go into git")
    years = range(args.from_year, (args.to_year or today.year) + 1)
    search = (asf_transport or catalogue.asf_transport) if args.archive == "asf" else transport
    rows, failed = [], []
    for iso3 in sorted(grouped):
        try:
            country_rows, _ = exposure.rows_for_country(iso3, grouped[iso3], years, cell=args.cell, transport=search,
                                                        archive=args.archive, today=today,
                                                        edge_km=getattr(args, "edge_km", 0.0),
                                                        at=getattr(args, "at", "square"),
                                                        minimum=getattr(args, "minimum", None),
                                                        verdicts=verdicts)
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError, ConnectionError) as error:
            failed.append(iso3)
            print(f"{iso3}: search failed after retries ({type(error).__name__} {getattr(error, 'code', '')}); left out", file=sys.stderr)
            continue
        rows += country_rows
        print(f"{iso3}: {sum(r['events'] for r in country_rows)} events", file=sys.stderr)
    meta = {"ran_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "archive": args.archive,
            "cell_degrees": args.cell, "minimum": getattr(args, "minimum", None) or assess.minimum_looks(91), "years": [years.start, years.stop - 1],
            "events_file": args.events.name, "read": note["read"], "left_out_vague_location": note["vague_location"],
            "left_out_unreadable": note["unreadable"], "outside_every_outline": outside,
            "weight_column": note["weight_column"], "search_failed": failed,
            "part": f"{part + 1}/{parts}", "countries": sorted(grouped),
            "edge_km": getattr(args, "edge_km", 0.0), "at": getattr(args, "at", "square"),
            "outlines": resolution}
    if verdicts is not None:
        exposure.write_verdicts(verdicts, args.verdicts)
    print(str(exposure.write(rows, meta, args.out)))
    return 0


def run_blind(args, *, transport, fetch_boundaries, today) -> int:
    areas = load_watchlist(args.watchlist)
    wanted = {code.strip().upper() for code in args.areas.split(",") if code.strip()}
    if wanted:
        areas = [a for a in areas if a.iso3 in wanted]
    outlines = boundaries.load_countries(args.local / "ne_110m_admin_0_countries.geojson", fetch=fetch_boundaries)
    years = range(args.from_year, (args.to_year or today.year) + 1)
    rows, provenance = [], []
    for area in areas:
        geometry = outlines.get(area.iso3)
        if geometry is None:
            continue
        saved = ledger.load_area(args.out, area.iso3, archive="planetary:blind", years=years, cell=args.cell, today=today)
        if saved is None:
            saved = ledger.blind_rows(area, geometry, years, cell=args.cell, transport=transport, today=today)
            ledger.save_area(args.out, area.iso3, *saved, archive="planetary:blind", years=years, cell=args.cell,
                             today=today)
        print(f"{area.iso3}: {len(saved[0])} quarters", file=sys.stderr)
        rows += saved[0]
        provenance += saved[1]
    meta = {"ran_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "catalogue": "Microsoft Planetary Computer STAC (sentinel-1-grd, sentinel-2-l2a)",
            "cell_degrees": args.cell, "minimum": getattr(args, "minimum", None) or assess.minimum_looks(91), "years": [years.start, years.stop - 1]}
    print(str(ledger.write_blind(rows, meta, provenance, args.out)))
    return 0


def run_plan(args, *, transport, fetch_boundaries) -> int:
    import csv
    import json

    from . import plans

    if "local" not in args.plans.resolve().parts:
        raise SystemExit("--plans must sit in a folder named local")
    files = sorted(args.plans.glob("*.kml"))
    if not files:
        raise SystemExit(f"no .kml plan files in {args.plans}")
    read = plans.read_plans(files)
    reach = plans.covered_until(read)
    short = {sat: until.date().isoformat() for sat, until in reach.items() if until.date() < args.last}
    holes = plans.holes(read, args.first, args.last)
    for satellite, missing in holes.items():
        print(f"{satellite}: no plan file covers {'; '.join(' to '.join(m) for m in missing)}; its passes there are "
              "missing from the count", file=sys.stderr)
    planned = plans.in_window(plans.combine(read), args.first, args.last)
    outlines = boundaries.load_countries(args.local / "ne_110m_admin_0_countries.geojson", fetch=fetch_boundaries)
    wanted = [c.strip().upper() for c in args.areas.split(",") if c.strip()] or sorted(outlines)
    rows = []
    for iso3 in wanted:
        if iso3 not in outlines:
            continue
        geometry = outlines[iso3]
        found = plans.count_by_country(planned, {iso3: geometry}, cell=args.cell, minimum=args.minimum)
        if not found:
            continue
        row = {"iso3": iso3, "cells": found[0]["cells"], "plan_share_with_none": found[0]["share_with_none"],
               "plan_share_below_minimum": found[0]["share_below_minimum"], "plan_passes": found[0]["passes"]}
        if args.check:
            try:
                items, _ = plans.archive_items(geometry, args.first, args.last, transport=transport)
            except (urllib.error.URLError, OSError, ValueError) as error:
                print(f"{iso3}: archive search failed ({type(error).__name__})", file=sys.stderr)
                row["search_failed"] = 1
                rows.append(row)
                continue
            got = plans.count_by_country(items, {iso3: geometry}, cell=args.cell, minimum=args.minimum)[0]
            row.update({"archive_share_with_none": got["share_with_none"],
                        "archive_share_below_minimum": got["share_below_minimum"], "archive_passes": got["passes"],
                        "archive_platforms": " ".join(sorted({i["platform"] for i in items if i["platform"]})),
                        "search_failed": 0})
        rows.append(row)
        print(f"{iso3}: plan {row['plan_share_with_none']}", file=sys.stderr)
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "plan.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else ["iso3"])
        writer.writeheader()
        writer.writerows(rows)
    meta = {"window": [args.first.isoformat(), args.last.isoformat()], "minimum": args.minimum, "cell": args.cell,
            "plan_files": len(files), "satellites": sorted(reach), "plans_end_before_window_end": short,
            "window_not_covered_by_plans": holes,
            "check": args.check}
    (args.out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
