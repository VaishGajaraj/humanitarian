"""What could part 1's main test (H1) have seen? Added 23 December 2026, after the results.

A test that finds nothing says little unless we know how big a change it would have
caught. This reads only the committed ``results/area_years.csv`` and reports:

- the interval on the mean change in disagreement D when calendar years are drawn once
  for all five pairs (three of them share a control area, which the pre-registered
  interval ignored);
- how often H1 as written would have passed if D had really risen by a given amount after
  onset in every treated area;
- what a value of D means as a correlation between the two rainfall records.

It changes no verdict: H1's pass mark stays as pre-registered.
"""

from __future__ import annotations

import math

from hcommon import stats

from . import study

RISES = (0.0, 0.05, 0.1, 0.15, 0.2)


def correlation_for(d: float) -> float:
    """Correlation of two standard normal scores whose mean absolute gap is ``d``."""

    return 1 - math.pi * d * d / 4


def _pairs(table: dict, measure: str) -> list:
    out = []
    for pair in study.PAIRS:
        gap = stats.gap_series(table[pair.treated][measure], table[pair.control][measure])
        out.append((gap, *study.periods(pair, sorted(gap))))
    return out


def pass_rate(pairs: list, rise: float, *, repeats: int = 300, draws: int = 300, seed: int = 0) -> float:
    """Share of reshuffled records in which H1 as written passes when every treated area's D
    rises by ``rise`` after onset. A reshuffled record keeps each pair's year-to-year scatter
    around its own before and after means, with calendar years drawn once for all pairs."""

    import numpy as np

    rng = np.random.default_rng(seed)
    years = sorted({y for gap, _, _ in pairs for y in gap})
    scatter = []
    for gap, before, after in pairs:
        left = {}
        for span in (before, after):
            mean = sum(gap[y] for y in span) / len(span)
            grow = math.sqrt(len(span) / (len(span) - 1))  # residuals run small by this factor
            left.update({y: (gap[y] - mean) * grow for y in span})
        scatter.append(left)
    passes = 0
    for k in range(repeats):
        source = dict(zip(years, rng.choice(years, len(years))))
        shifted = []
        for (gap, before, after), left in zip(pairs, scatter):
            usable = sorted(left)
            pick = {y: left[source[y]] if source[y] in left else left[usable[int(rng.integers(len(usable)))]]
                    for y in usable}
            shifted.append(({y: v + (rise if y in after else 0.0) for y, v in pick.items()}, before, after))
        up = sum(stats.did(*p) > 0 for p in shifted)
        passes += up >= 4 and stats.bootstrap_mean_did(shifted, draws=draws, seed=k)[1] > 0
    return passes / repeats


def report(rows: list[dict]) -> dict:
    table: dict = {}
    for r in rows:
        area = table.setdefault(r["area"], {"D": {}, "F": {}})
        for m in ("D", "F"):
            area[m][int(r["season_year"])] = float(r[m])
    pairs = _pairs(table, "D")
    level = {k: sum(v["D"].values()) / len(v["D"]) for k, v in table.items()}
    mean_level = sum(level[p.treated] for p in study.PAIRS) / len(study.PAIRS)
    out = {"mean_D_by_area": {k: round(v, 3) for k, v in sorted(level.items())},
           "mean_D_treated_areas": round(mean_level, 3)}
    for m in ("D", "F"):
        est, lo, hi = stats.bootstrap_mean_did(_pairs(table, m), draws=5000, seed=0, shared_years=True)
        out[f"mean_did_{m}_years_drawn_once_for_all_pairs"] = [round(v, 4) for v in (est, lo, hi)]
    out["H1_pass_rate_if_D_rose_by"] = {f"{r:.2f}": round(pass_rate(pairs, r), 2) for r in RISES}
    out["correlation_of_the_two_records"] = {
        f"D = {mean_level + r:.2f}": round(correlation_for(mean_level + r), 2) for r in RISES}
    return out
