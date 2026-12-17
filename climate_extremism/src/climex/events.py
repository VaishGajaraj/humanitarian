"""Part 2: the conflict-event tests (PREREGISTRATION_events.md).

Q4: are fighting events recorded less precisely, from fewer sources, in dry seasons?
Q5: does the choice of rainfall record change the climate-conflict slope?

Reads UCDP GED from the git-ignored local folder; writes only per-area, per-season
counts and the test record.
"""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path

from hcommon import stats, ucdp
from hcommon.periods import season_months

from . import agreement, rain, study

PRECISE = (1, 2)
PLACEABLE = (1, 2, 3, 4)
MIN_EVENTS = 10


def season_of(area: study.Area) -> dict[tuple[int, int], int]:
    """(year, month) to the season year it belongs to, for this area."""

    return {ym: s for s in study.season_years(area) for ym in season_months(s, area.season)}


def area_season_events(events, shapes: dict, treated: list[str]):
    """Placeable events (where_prec 1 to 4) grouped by (area, season year)."""

    from hcommon.events import place_in_areas

    placeable = [e for e in events if e.where_prec in PLACEABLE]
    grouped, _ = place_in_areas(placeable, {k: shapes[k] for k in treated})
    out = defaultdict(list)
    for key, found in grouped.items():
        lookup = season_of(study.AREAS[key])
        for e in found:
            s = lookup.get((e.day.year, e.day.month))
            if s is not None:
                out[(key, s)].append(e)
    return out


def question4(by_season, rain_z: dict[tuple[str, int], float]) -> tuple[list[dict], dict]:
    rows = []
    for pair in study.PAIRS:
        for s in study.season_years(study.AREAS[pair.treated]):
            found = by_season.get((pair.treated, s), [])
            sourced = [e.sources for e in found if e.sources and e.sources >= 1]
            rows.append({"area": pair.treated, "season_year": s, "after_onset": int(s >= pair.onset + 1),
                         "events": len(found),
                         "P": round(sum(e.where_prec in PRECISE for e in found) / len(found), 4) if found else "",
                         "S": round(sum(math.log(n) for n in sourced) / len(sourced), 4) if sourced else "",
                         "R": round(rain_z[(pair.treated, s)], 4)})
    used = [r for r in rows if r["after_onset"] and r["events"] >= MIN_EVENTS and r["S"] != "" and math.isfinite(r["R"])]
    groups = [r["area"] for r in used]
    result = {"area_seasons_used": len(used), "events_used": sum(r["events"] for r in used)}
    for name, measure in (("H4a", "P"), ("H4b", "S")):
        slope, p = stats.permutation_within([r[measure] for r in used], [r["R"] for r in used], groups,
                                            draws=5000, seed=0)
        result[name] = {"measure": measure, "slope": slope, "p_one_sided": p, "passes": slope > 0 and p < 0.05}
    return rows, result


def _z_cells(product: str, area: study.Area, rows, cols, local: Path):
    import numpy as np

    years = list(range(study.FIRST_YEAR, study.LAST_YEAR + 1))
    seasons = study.season_years(area)
    if product == "chirps":
        sums = np.stack([np.load(local / "rain" / "chirps" / f"{y}.npz")["sums"] for y in years])
        totals = np.zeros((len(seasons), rows.size))
        ok = np.ones((len(seasons), rows.size), dtype=bool)
        for k, s in enumerate(seasons):
            for y, m in season_months(s, area.season):
                v = sums[y - study.FIRST_YEAR, m - 1][rows, cols]
                ok[k] &= np.isfinite(v)
                totals[k] += np.nan_to_num(v)
    else:
        sums, valid = rain.load_months(product, years, local / "rain")
        totals, ok = agreement.season_totals(sums, valid, study.FIRST_YEAR, seasons, area.season, rows, cols)
    return agreement.standardise(totals, ok)


def question5(events, shapes: dict, local: Path, *, periods: bool = False) -> tuple[list[dict], dict]:
    """Question 5 as pre-registered (cells resampled). ``periods=True`` is an unplanned
    robustness check that resamples season-years too (see docs/critique.md)."""
    import numpy as np

    precise = [e for e in events if e.where_prec in PRECISE]
    out, changed = [], 0
    for pair in study.PAIRS:
        area = study.AREAS[pair.treated]
        rows, cols = agreement.area_cells(shapes[pair.treated], rain.STUDY_BOX)
        seasons = study.season_years(area)
        z = {p: _z_cells(p, area, rows, cols, local) for p in ("persiann", "cmorph", "chirps")}
        complete = np.all([np.isfinite(v).all(axis=0) for v in z.values()], axis=0)  # cells with every season
        cell_index = {(int(rain.STUDY_BOX.i0 + c), int(rain.STUDY_BOX.j0 + r)): n
                      for n, (r, c) in enumerate(zip(rows, cols))}
        lookup = season_of(area)
        hit = np.zeros((len(seasons), rows.size))
        for e in precise:
            n = cell_index.get((math.floor(e.lon / 0.25), math.floor(e.lat / 0.25)))
            s = lookup.get((e.day.year, e.day.month))
            if n is not None and s is not None:
                hit[seasons.index(s), n] = 1
        y = hit[:, complete].T
        record = {"area": pair.treated, "cells": int(complete.sum()), "seasons": len(seasons),
                  "share_cell_seasons_with_event": round(float(y.mean()), 4)}
        signs, excludes = set(), set()
        for p, values in z.items():
            est, lo, hi = stats.two_way_bootstrap(y, values[:, complete].T, draws=1000, seed=0, periods=periods)
            record[f"slope_{p}"], record[f"lo_{p}"], record[f"hi_{p}"] = est, lo, hi
            signs.add(est > 0)
            excludes.add(lo > 0 or hi < 0)
        record["changes_with_record"] = len(signs) > 1 or len(excludes) > 1
        changed += record["changes_with_record"]
        out.append(record)
    return out, {"H5": {"areas_where_conclusion_changes": changed, "passes": changed >= 2}}


def rain_z_from_results(path: Path) -> dict[tuple[str, int], float]:
    with path.open(newline="") as handle:
        return {(r["area"], int(r["season_year"])): (float(r["mean_z_persiann"]) + float(r["mean_z_cmorph"])) / 2
                for r in csv.DictReader(handle)}


def load_events(local: Path):
    return ucdp.read(ucdp.download(local / "ucdp"))
