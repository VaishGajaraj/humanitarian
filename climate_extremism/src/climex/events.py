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
    kept = [r for r in rows if r["after_onset"] and r["events"] >= MIN_EVENTS and math.isfinite(r["R"])]
    result = {}
    for name, measure in (("H4a", "P"), ("H4b", "S")):
        # Each test keeps the area-seasons where its own measure exists. UCDP gives no source
        # count for most events before 2013; that must not drop a season from the precision test.
        used = [r for r in kept if r[measure] != ""]
        slope, p = stats.permutation_within([r[measure] for r in used], [r["R"] for r in used],
                                            [r["area"] for r in used], draws=5000, seed=0)
        result[name] = {"measure": measure, "slope": slope, "p_one_sided": p, "passes": slope > 0 and p < 0.05,
                        "area_seasons_used": len(used), "events_used": sum(r["events"] for r in used)}
    known = sum(1 for (area, _), found in by_season.items() for e in found if e.sources and e.sources >= 1)
    result["events_in_seasons"] = sum(len(found) for found in by_season.values())
    result["events_with_a_source_count"] = known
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



def _area_panel(pair, precise, shapes: dict, local: Path, block_degrees: float | None = None) -> dict:
    """One treated area as a 0.25 degree cell x season-year panel: rain z for the three
    records, precise-event hits and counts, the cells complete in every record, and
    (with ``block_degrees``) the block label of each complete cell."""
    import numpy as np

    area = study.AREAS[pair.treated]
    rows, cols = agreement.area_cells(shapes[pair.treated], rain.STUDY_BOX)
    seasons = study.season_years(area)
    z = {p: _z_cells(p, area, rows, cols, local) for p in ("persiann", "cmorph", "chirps")}
    complete = np.all([np.isfinite(v).all(axis=0) for v in z.values()], axis=0)  # cells with every season
    cell_index = {(int(rain.STUDY_BOX.i0 + c), int(rain.STUDY_BOX.j0 + r)): n
                  for n, (r, c) in enumerate(zip(rows, cols))}
    lookup = season_of(area)
    hit = np.zeros((len(seasons), rows.size))
    count = np.zeros((len(seasons), rows.size))
    for e in precise:
        n = cell_index.get((math.floor(e.lon / 0.25), math.floor(e.lat / 0.25)))
        s = lookup.get((e.day.year, e.day.month))
        if n is not None and s is not None:
            hit[seasons.index(s), n] = 1
            count[seasons.index(s), n] += 1
    blocks = None
    if block_degrees:
        per = round(block_degrees / 0.25)
        blocks = [((rain.STUDY_BOX.i0 + int(c)) // per, (rain.STUDY_BOX.j0 + int(r)) // per)
                  for r, c in zip(rows[complete], cols[complete])]
    return {"seasons": seasons, "z": z, "complete": complete, "hit": hit, "count": count, "blocks": blocks}


def question5(events, shapes: dict, local: Path, *, periods: bool = False, block_degrees: float | None = None,
              lag: bool = False, counts: bool = False, lead: bool = False,
              shuffle: bool = False) -> tuple[list[dict], dict]:
    """Question 5 as pre-registered (cells resampled). ``periods=True`` also resamples
    season-years (validation check). Amendment 1 adds ``block_degrees`` (resample whole
    squares of cells), ``lag`` (season k outcome on season k-1 rain) and ``counts``
    (log(1 + precise events) instead of any/none). Amendment 2 adds two placebos:
    ``lead`` (season k outcome on season k+1 rain) and ``shuffle`` (season-years of rain
    reordered as whole maps; adds p_<record> from stats.period_permutation)."""
    import numpy as np

    precise = [e for e in events if e.where_prec in PRECISE]
    out, changed = [], 0
    for pair in study.PAIRS:
        panel = _area_panel(pair, precise, shapes, local, block_degrees)
        seasons, z, complete, blocks = panel["seasons"], panel["z"], panel["complete"], panel["blocks"]
        y = (np.log1p(panel["count"]) if counts else panel["hit"])[:, complete].T
        record = {"area": pair.treated, "cells": int(complete.sum()), "seasons": len(seasons),
                  "share_cell_seasons_with_event": round(float(y.mean()), 4)}
        signs, excludes = set(), set()
        if blocks is not None:
            record["blocks"] = len(set(blocks))
        for p, values in z.items():
            x = values[:, complete].T
            yy = y
            if lag:
                x, yy = x[:, :-1], y[:, 1:]
            if lead:
                x, yy = x[:, 1:], y[:, :-1]
            if shuffle:
                record[f"p_{p}"] = stats.period_permutation(yy, x, draws=1000, seed=0)[1]
            est, lo, hi = stats.two_way_bootstrap(yy, x, draws=1000, seed=0, periods=periods, blocks=blocks)
            record[f"slope_{p}"], record[f"lo_{p}"], record[f"hi_{p}"] = est, lo, hi
            signs.add(est > 0)
            excludes.add(lo > 0 or hi < 0)
        record["changes_with_record"] = len(signs) > 1 or len(excludes) > 1
        changed += record["changes_with_record"]
        out.append(record)
    return out, {"H5": {"areas_where_conclusion_changes": changed, "passes": changed >= 2}}


def _excludes_zero(record: dict, product: str) -> bool:
    return record[f"lo_{product}"] > 0 or record[f"hi_{product}"] < 0


def amendment1(events, shapes: dict, local: Path) -> dict:
    """The three Question 5 robustness checks of Amendment 1, with its pass mark."""

    out = {}
    for name, options in (("blocks_1deg_and_seasons", {"periods": True, "block_degrees": 1.0}),
                          ("lag1_cells_and_seasons", {"periods": True, "lag": True}),
                          ("counts_cells_and_seasons", {"periods": True, "counts": True})):
        rows, h5 = question5(events, shapes, local, **options)
        out[name] = {**h5, "by_area": rows}
    euphrates = next(r for r in out["blocks_1deg_and_seasons"]["by_area"] if r["area"] == "euphrates_tigris")
    out["euphrates_link_holds"] = (_excludes_zero(euphrates, "persiann") and _excludes_zero(euphrates, "chirps")
                                   and not _excludes_zero(euphrates, "cmorph"))
    return out


def amendment2(events, shapes: dict, local: Path) -> dict:
    """The two placebo checks of Amendment 2, with its pass mark."""

    lead_rows, lead_h5 = question5(events, shapes, local, periods=True, lead=True)
    shuffle_rows, _ = question5(events, shapes, local, shuffle=True)
    shuffled = [{k: r[k] for k in r if k == "area" or k.startswith("slope_") or k.startswith("p_")}
                for r in shuffle_rows]
    lead_e = next(r for r in lead_rows if r["area"] == "euphrates_tigris")
    shuf_e = next(r for r in shuffled if r["area"] == "euphrates_tigris")
    holds = all(not _excludes_zero(lead_e, p) and shuf_e[f"p_{p}"] < 0.05 for p in ("persiann", "chirps"))
    return {"next_season_rain_cells_and_seasons": {**lead_h5, "by_area": lead_rows},
            "shuffled_years": shuffled, "euphrates_link_not_placebo": holds}


DECISIVE_FIRST, DECISIVE_LAST = 1999, 2024


def decisive_panel(precise, shapes: dict, local: Path, first: int, last: int) -> list[dict]:
    """Amendment 3's model for each treated area: any event in the 0.25 degree
    cell-season on this, previous and next season's rain z together, with cell,
    season-year and per-cell straight-line trend effects; 1 x 1 degree blocks and
    season-years resampled (1,000 draws, seed 0). ``precise`` is any list of events with
    ``day``, ``lat`` and ``lon`` (UCDP here, GDELT in part 3); seasons ``first`` to
    ``last`` whose neighbours both exist."""
    import numpy as np

    by_area = []
    for pair in study.PAIRS:
        panel = _area_panel(pair, precise, shapes, local, block_degrees=1.0)
        seasons, complete = panel["seasons"], panel["complete"]
        keep = [k for k, s in enumerate(seasons)
                if first <= s <= last and s - 1 in seasons and s + 1 in seasons]
        index = {s: k for k, s in enumerate(seasons)}
        now = np.array(keep)
        before = np.array([index[seasons[k] - 1] for k in keep])
        after = np.array([index[seasons[k] + 1] for k in keep])
        y = panel["hit"][:, complete].T[:, now]
        t = np.array([seasons[k] for k in keep], dtype=float)
        record = {"area": pair.treated, "cells": int(complete.sum()), "blocks": len(set(panel["blocks"])),
                  "first_season": int(t[0]), "last_season": int(t[-1]),
                  "share_cell_seasons_with_event": round(float(y.mean()), 4)}
        for p, values in panel["z"].items():
            x = values[:, complete].T
            fitted = stats.panel_bootstrap(y, [x[:, now], x[:, before], x[:, after]], unit_trends=True, t=t,
                                           blocks=panel["blocks"], periods=True, draws=1000, seed=0)
            for name, (est, lo, hi) in zip(("this", "previous", "next"), fitted):
                record[f"{name}_{p}"], record[f"{name}_lo_{p}"], record[f"{name}_hi_{p}"] = est, lo, hi
        by_area.append(record)
    return by_area


def decisive_passes(record: dict) -> bool:
    """Amendment 3's pass mark for one area: for PERSIANN and CHIRPS, this season's
    interval wholly below zero and next season's including zero."""

    return all(record[f"this_hi_{p}"] < 0 and record[f"next_lo_{p}"] <= 0 <= record[f"next_hi_{p}"]
               for p in ("persiann", "chirps"))


def chance_hits(by_area: list[dict]) -> dict:
    """How many of the table's 95% intervals exclude zero, against the number expected
    by chance (5% of them)."""

    found, tested = [], 0
    for r in by_area:
        for name in ("this", "previous", "next"):
            for p in ("persiann", "cmorph", "chirps"):
                tested += 1
                if r[f"{name}_lo_{p}"] > 0 or r[f"{name}_hi_{p}"] < 0:
                    found.append(f"{r['area']} {name} {p}")
    return {"intervals": tested, "excluding_zero": len(found), "expected_by_chance": round(0.05 * tested, 2),
            "which": found}


def amendment3(events, shapes: dict, local: Path) -> dict:
    """Amendment 3: the decisive panel on UCDP precise events, seasons 1999 to 2024.
    Pass mark judged on Euphrates/Tigris only."""

    precise = [e for e in events if e.where_prec in PRECISE]
    by_area = decisive_panel(precise, shapes, local, DECISIVE_FIRST, DECISIVE_LAST)
    passes = decisive_passes(next(r for r in by_area if r["area"] == "euphrates_tigris"))
    return {"by_area": by_area, "euphrates_passes": passes,
            "verdict": "supported, with caveats" if passes else "retired"}


def rain_z_from_results(path: Path) -> dict[tuple[str, int], float]:
    with path.open(newline="") as handle:
        return {(r["area"], int(r["season_year"])): (float(r["mean_z_persiann"]) + float(r["mean_z_cmorph"])) / 2
                for r in csv.DictReader(handle)}


def load_events(local: Path):
    return ucdp.read(ucdp.download(local / "ucdp"))
