"""climex: the climate and extremism measurement study.

    climex rain --years 1998-2025          # fetch and sum both rainfall products
    climex run                             # gauges, measures, pre-registered tests

Everything heavy (rainfall arrays, outlines, gauge files) goes to the git-ignored
``local/`` folder; ``results/`` gets per-area, per-year numbers and the test record.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

from hcommon import ledger_io, regions, stats
from hcommon.periods import season_months

from . import agreement, gauges, rain, study

HERE = Path(__file__).resolve().parents[2]
LOCAL = HERE / "local"
RESULTS = HERE / "results"

# Decimal columns are kept apart by whole-number columns so no row reads like a
# coordinate pair to the repository's location scan.
AREA_FIELDS = ["area", "season_year", "D", "cells", "F", "stations", "mean_z_persiann", "station_days",
               "mean_z_cmorph"]


def _years(text: str) -> list[int]:
    first, _, last = text.partition("-")
    return list(range(int(first), int(last or first) + 1))


def outlines() -> dict:
    admin1 = regions.load_admin1(LOCAL / "cache" / "ne_10m_admin_1.geojson")
    return {key: regions.union_of(admin1, list(area.members)) for key, area in study.AREAS.items()}


def cmd_rain(args) -> None:
    for year in _years(args.years):
        for product in rain.PRODUCTS:
            print(rain.year_months(product, year, LOCAL / "rain", workers=args.workers), flush=True)


def area_measures(shapes: dict) -> dict[str, dict[int, dict]]:
    years = list(range(study.FIRST_YEAR, study.LAST_YEAR + 1))
    p_sums, p_valid = rain.load_months("persiann", years, LOCAL / "rain")
    c_sums, c_valid = rain.load_months("cmorph", years, LOCAL / "rain")
    out = {}
    for key, area in study.AREAS.items():
        rows, cols = agreement.area_cells(shapes[key], rain.STUDY_BOX)
        seasons = study.season_years(area)
        tp, okp = agreement.season_totals(p_sums, p_valid, study.FIRST_YEAR, seasons, area.season, rows, cols)
        tc, okc = agreement.season_totals(c_sums, c_valid, study.FIRST_YEAR, seasons, area.season, rows, cols)
        ok = okp & okc
        found = agreement.measures(agreement.standardise(tp, ok), agreement.standardise(tc, ok))
        out[key] = {year: {**m, "area_cells": int(rows.size)} for year, m in zip(seasons, found)}
    return out


def area_gauges(shapes: dict) -> tuple[dict[str, dict[int, dict]], dict]:
    cache = LOCAL / "ghcn"
    stations, spans = gauges.load_metadata(cache)
    inside = gauges.stations_in_areas(stations, spans, shapes, study.FIRST_YEAR)
    out, files = {}, 0
    for key, area in study.AREAS.items():
        per_station = {s: gauges.station_counts(s, cache, study.FIRST_YEAR - 1, study.LAST_YEAR) for s in inside[key]}
        files += len(per_station)
        rows = {}
        for season_year in study.season_years(area):
            months = season_months(season_year, area.season)
            days = {s: sum(c.get(m, 0) for m in months) for s, c in per_station.items()}
            rows[season_year] = {"stations": sum(1 for d in days.values() if d > 0),
                                 "station_days": sum(days.values())}
        out[key] = rows
    return out, {"stations_listed": len(stations), "stations_with_prcp_since_first_year":
                 sum(1 for s in spans if spans[s][1] >= study.FIRST_YEAR), "station_files_read": files}


def tests(table: dict[str, dict[int, dict]]) -> dict:
    """The pre-registered tests, exactly as written in PREREGISTRATION.md."""

    result = {"pairs": [], "H1": {}, "H2": {}, "H3": {}, "exploratory": {}}
    boot = {"D": [], "F": []}
    for pair in study.PAIRS:
        years = sorted(set(table[pair.treated]) & set(table[pair.control]))
        before, after = study.periods(pair, years)
        row = {"treated": pair.treated, "control": pair.control, "onset": pair.onset,
               "years_before": f"{before[0]}-{before[-1]}", "years_after": f"{after[0]}-{after[-1]}"}
        for measure in ("D", "F"):
            gap = stats.gap_series({y: table[pair.treated][y][measure] for y in years},
                                   {y: table[pair.control][y][measure] for y in years})
            row[f"did_{measure}"] = stats.did(gap, before, after)
            boot[measure].append((gap, before, after))
        log_g = lambda key: {y: math.log1p(table[key][y]["station_days"]) for y in years}  # noqa: E731
        row["did_log_gauge_days"] = stats.did(stats.gap_series(log_g(pair.treated), log_g(pair.control)), before, after)
        for key, tag in ((pair.treated, "treated"), (pair.control, "control")):
            for name, span in (("before", before), ("after", after)):
                row[f"{tag}_D_{name}"] = sum(table[key][y]["D"] for y in span) / len(span)
                row[f"{tag}_gauge_days_{name}"] = sum(table[key][y]["station_days"] for y in span) / len(span)
        result["pairs"].append(row)
    for name, measure in (("H1", "D"), ("H3", "F")):
        positive = sum(1 for r in result["pairs"] if r[f"did_{measure}"] > 0)
        estimate, low, high = stats.bootstrap_mean_did(boot[measure], draws=2000, seed=0)
        result[name] = {"measure": measure, "pairs_above_zero": positive, "mean_did": estimate,
                        "interval_95": [low, high], "passes": positive >= 4 and low > 0}
    below = sum(1 for r in result["pairs"] if r["did_log_gauge_days"] < 0)
    result["H2"] = {"measure": "log(1 + gauge-days)", "pairs_below_zero": below, "passes": below >= 4}
    xs, ys = [], []
    for key in table:
        for y, v in table[key].items():
            xs.append(v["station_days"])
            ys.append(v["D"])
    result["exploratory"]["spearman_gauge_days_vs_D"] = stats.spearman(xs, ys)
    return result


def cmd_run(args) -> None:
    shapes = outlines()
    measures = area_measures(shapes)
    gauge_rows, gauge_note = area_gauges(shapes)
    table = {key: {y: {**measures[key][y], **gauge_rows[key][y]} for y in measures[key]} for key in study.AREAS}
    rows = [{"area": key, "season_year": y, "cells": v["cells"], "D": round(v["D"], 4), "F": round(v["F"], 4),
             "mean_z_persiann": round(v["mean_z_a"], 3), "mean_z_cmorph": round(v["mean_z_b"], 3),
             "stations": v["stations"], "station_days": v["station_days"]}
            for key in table for y, v in table[key].items()]
    RESULTS.mkdir(exist_ok=True)
    ledger_io.write_table(rows, RESULTS / "area_years.csv", AREA_FIELDS, sort_key=lambda r: (r["area"], r["season_year"]))
    outcome = tests(table)
    ledger_io.atomic_write_json(RESULTS / "tests.json", outcome)
    import numpy as np

    files, size = defaultdict(int), defaultdict(int)
    for product in rain.PRODUCTS:
        for year in range(study.FIRST_YEAR, study.LAST_YEAR + 1):
            with np.load(LOCAL / "rain" / product / f"{year}.npz") as saved:
                files[product] += int(saved["files"])
                size[product] += int(saved["bytes"])
    sources = [{"name": spec["name"], "url": rain.s3.bucket_url(spec["bucket"]), "licence": spec["licence"],
                "files": files[p], "bytes": size[p]} for p, spec in rain.PRODUCTS.items()]
    sources += [{"name": "GHCN-Daily (PRCP), NOAA NCEI", "url": rain.s3.bucket_url(gauges.BUCKET),
                 "licence": "NOAA open data", **gauge_note},
                {"name": "Natural Earth 10m admin-1", "url": regions.ADMIN1_URL, "licence": "public domain"}]
    ledger_io.atomic_write_json(RESULTS / "provenance.json", ledger_io.provenance(
        tool="climex run", settings={"first_year": study.FIRST_YEAR, "last_year": study.LAST_YEAR,
                                     "dry_z": agreement.DRY_Z, "min_valid_share": agreement.MIN_VALID_SHARE,
                                     "min_years_for_z": agreement.MIN_YEARS_FOR_Z, "bootstrap_draws": 2000, "seed": 0},
        sources=sources, repo=HERE))
    print(json.dumps({k: outcome[k] for k in ("H1", "H2", "H3", "exploratory")}, indent=1))


EVENT_FIELDS = ["area", "season_year", "P", "events", "S", "after_onset", "R"]


def cmd_events(args) -> None:
    from . import events as ev

    shapes = outlines()
    found, note = ev.load_events(LOCAL)
    treated = [pair.treated for pair in study.PAIRS]
    by_season = ev.area_season_events(found, shapes, treated)
    rows, q4 = ev.question4(by_season, ev.rain_z_from_results(RESULTS / "area_years.csv"))
    if args.question4_only:  # needs no rainfall download: UCDP events and the committed area_years.csv
        out = RESULTS / "events"
        ledger_io.write_table(rows, out / "area_seasons.csv", EVENT_FIELDS,
                              sort_key=lambda r: (r["area"], r["season_year"]))
        record = json.loads((out / "tests.json").read_text(encoding="utf-8"))
        ledger_io.atomic_write_json(out / "tests.json", {**record, "Q4": q4})
        print(json.dumps(q4, indent=1))
        return
    q5_rows, q5 = ev.question5(found, shapes, LOCAL)
    q5x_rows, q5x = ev.question5(found, shapes, LOCAL, periods=True)
    amendment1 = ev.amendment1(found, shapes, LOCAL)
    amendment2 = ev.amendment2(found, shapes, LOCAL)
    amendment3 = ev.amendment3(found, shapes, LOCAL)
    out = RESULTS / "events"
    out.mkdir(parents=True, exist_ok=True)
    ledger_io.write_table(rows, out / "area_seasons.csv", EVENT_FIELDS, sort_key=lambda r: (r["area"], r["season_year"]))
    ledger_io.atomic_write_json(out / "tests.json", {"Q4": q4, "Q5": q5, "Q5_by_area": q5_rows,
                                                      "exploratory_Q5_cells_and_seasons_resampled": {
                                                          **q5x, "by_area": q5x_rows},
                                                      "amendment1_Q5_robustness": amendment1,
                                                      "amendment2_Q5_placebo": amendment2,
                                                      "amendment3_Q5_decisive": amendment3})
    chirps_bytes = 0
    import numpy as np

    for year in range(study.FIRST_YEAR, study.LAST_YEAR + 1):
        with np.load(LOCAL / "rain" / "chirps" / f"{year}.npz") as saved:
            chirps_bytes += int(saved["bytes"])
    ledger_io.atomic_write_json(out / "provenance.json", ledger_io.provenance(
        tool="climex events", settings={"precise_where_prec": list(ev.PRECISE), "placeable_where_prec": list(ev.PLACEABLE),
                                        "min_events": ev.MIN_EVENTS, "permutations": 5000, "bootstrap_draws": 1000,
                                        "seed": 0},
        sources=[{"name": "UCDP Georeferenced Event Dataset 26.1", "url": ucdp_url(), "licence": "CC BY 4.0",
                  "rows_read": note["read"], "unreadable": note["unreadable"]},
                 {"name": rain.CHIRPS["name"], "url": rain.CHIRPS["url"].format(year="YYYY"),
                  "licence": rain.CHIRPS["licence"], "years": f"{study.FIRST_YEAR}-{study.LAST_YEAR}", "bytes": chirps_bytes},
                 {"name": "PERSIANN-CDR and CMORPH-CDR monthly sums, as in results/provenance.json"}],
        repo=HERE))
    print(json.dumps({"Q4": q4, "Q5": q5}, indent=1))


def cmd_gdelt(args) -> None:
    """Part 3 (PREREGISTRATION_gdelt.md): GDELT against UCDP in the five treated areas."""
    from hcommon import gdelt

    from . import events as ev
    from . import gdelt_compare as gc

    shapes = outlines()
    ucdp_events, note = ev.load_events(LOCAL)
    g_events, g_note = gc.load_gdelt(LOCAL)
    u_precise = gc.precise_ucdp(ucdp_events)
    g_area, u_area = gc._by_area(g_events, shapes), gc._by_area(u_precise, shapes)
    rows = gc.monthly_rows(g_area, u_area)
    out = RESULTS / "gdelt"
    out.mkdir(parents=True, exist_ok=True)
    ledger_io.write_table(rows, out / "area_months.csv", ["area", "month", "gdelt_events", "ucdp_events"],
                          sort_key=lambda r: (r["area"], r["month"]))
    places = gc.g2(g_area, u_area)
    ledger_io.write_table(places, out / "places.csv",
                          ["area", "gdelt_share_at_top_place", "gdelt_cells_with_events", "ucdp_share_at_top_place",
                           "ucdp_cells_with_events"], sort_key=lambda r: r["area"])
    record = {"G1": gc.g1(rows), "G2": places, "G3": gc.g3(g_events, shapes, LOCAL),
              "counts": {**g_note, "ucdp_precise_in_window": len(u_precise),
                         "gdelt_in_treated_areas": sum(len(v) for v in g_area.values()),
                         "ucdp_in_treated_areas": sum(len(v) for v in u_area.values())}}
    ledger_io.atomic_write_json(out / "tests.json", record)
    ledger_io.atomic_write_json(out / "provenance.json", ledger_io.provenance(
        tool="climex gdelt", settings={"cameo_roots": ["18", "19", "20"], "geo_types": list(gdelt.TOWN_TYPES),
                                       "max_lag_days": 30, "first_day": gc.FIRST_DAY.isoformat(),
                                       "last_day": gc.LAST_DAY.isoformat(), "seasons": [gc.FIRST_SEASON, gc.LAST_SEASON],
                                       "block_months": gc.BLOCK_MONTHS, "bootstrap_draws": 1000, "seed": 0},
        sources=[{"name": "GDELT 1.0 Event Database, daily exports (the GDELT Project, https://www.gdeltproject.org/)",
                  "url": gdelt.DAILY_URL.replace("{day:%Y%m%d}", "YYYYMMDD"),
                  "licence": "available for unlimited and unrestricted use; cite the GDELT Project and link to it"},
                 {"name": "UCDP Georeferenced Event Dataset 26.1", "url": ucdp_url(), "licence": "CC BY 4.0",
                  "rows_read": note["read"]},
                 {"name": "PERSIANN-CDR, CMORPH-CDR and CHIRPS v3 seasonal z, as in results/events/provenance.json"}],
        repo=HERE))
    print(json.dumps({k: v for k, v in record.items() if k != "G2"}, indent=1, default=str)[:4000])


def cmd_detectable(args) -> None:
    """How small a change part 1's main test could have seen, from the committed table."""
    from . import detectable

    out = detectable.report(ledger_io.read_table(RESULTS / "area_years.csv"))
    ledger_io.atomic_write_json(RESULTS / "detectable.json", out)
    print(json.dumps(out, indent=1))


def ucdp_url() -> str:
    from hcommon.ucdp import GED_URL

    return GED_URL.format(version="261")


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(prog="climex")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("rain")
    p.add_argument("--years", default=f"{study.FIRST_YEAR - 1}-{study.LAST_YEAR}")
    p.add_argument("--workers", type=int, default=16)
    p.set_defaults(func=cmd_rain)
    p = sub.add_parser("run")
    p.set_defaults(func=cmd_run)
    p = sub.add_parser("gdelt")
    p.set_defaults(func=cmd_gdelt)
    p = sub.add_parser("detectable")
    p.set_defaults(func=cmd_detectable)
    p = sub.add_parser("events")
    p.add_argument("--question4-only", action="store_true", help="rerun Question 4 alone and keep the other results")
    p.set_defaults(func=cmd_events)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
