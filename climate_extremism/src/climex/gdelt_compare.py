"""Part 3: a curated (UCDP GED) and an automated (GDELT) event record, compared
(PREREGISTRATION_gdelt.md).

G1: do the two records rise and fall together month to month in each area?
G2: where does each record put its events? (described)
G3: Amendment 3's rain model with GDELT events as the outcome.

Reads both event files from the git-ignored local folder; writes only per-area monthly
counts, per-area descriptions and the test record.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from hcommon import gdelt, stats
from hcommon.events import place_in_areas

from . import events as ev
from . import study

FIRST_DAY, LAST_DAY = date(2013, 11, 1), date(2024, 12, 31)
FIRST_SEASON, LAST_SEASON = 2014, 2024
CORR_PASS, AREAS_NEEDED, BLOCK_MONTHS = 0.30, 4, 12


def months() -> list[tuple[int, int]]:
    out, y, m = [], FIRST_DAY.year, FIRST_DAY.month
    while (y, m) <= (LAST_DAY.year, LAST_DAY.month):
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def load_gdelt(local: Path) -> tuple[list, dict]:
    raw = gdelt.read_events(local / "gdelt", FIRST_DAY, LAST_DAY)
    kept = gdelt.dedupe(raw)
    return kept, {"rows_after_filters": len(raw), "events_after_dedupe": len(kept)}


def precise_ucdp(events) -> list:
    return [e for e in events if e.where_prec in ev.PRECISE and FIRST_DAY <= e.day <= LAST_DAY]


def _by_area(found, shapes: dict) -> dict:
    treated = {p.treated: shapes[p.treated] for p in study.PAIRS}
    grouped, _ = place_in_areas(found, treated)
    return grouped


def monthly_rows(g_area: dict, u_area: dict) -> list[dict]:
    rows = []
    for pair in study.PAIRS:
        g = Counter((e.day.year, e.day.month) for e in g_area.get(pair.treated, []))
        u = Counter((e.day.year, e.day.month) for e in u_area.get(pair.treated, []))
        for y, m in months():
            rows.append({"area": pair.treated, "month": f"{y}-{m:02d}", "gdelt_events": g[(y, m)],
                         "ucdp_events": u[(y, m)]})
    return rows


def g1(rows: list[dict]) -> dict:
    import numpy as np

    by_area = defaultdict(lambda: ([], []))
    for r in rows:
        by_area[r["area"]][0].append(r["gdelt_events"])
        by_area[r["area"]][1].append(r["ucdp_events"])
    out, tracking = [], 0
    for area, (g, u) in by_area.items():
        x, y = stats.detrend(np.log1p(g)), stats.detrend(np.log1p(u))
        est, lo, hi = stats.block_bootstrap_corr(x, y, block=BLOCK_MONTHS, draws=1000, seed=0)
        ok = est >= CORR_PASS and lo > 0
        tracking += ok
        out.append({"area": area, "months": len(g), "gdelt_events": int(sum(g)), "ucdp_events": int(sum(u)),
                    "spearman_detrended": round(est, 4), "lo": round(lo, 4), "hi": round(hi, 4), "tracks": ok})
    return {"by_area": out, "areas_tracking": tracking, "passes": tracking >= AREAS_NEEDED,
            "verdict": "GDELT tracks UCDP month to month" if tracking >= AREAS_NEEDED
            else "GDELT does not reliably track UCDP in these areas"}


def g2(g_area: dict, u_area: dict) -> list[dict]:
    out = []
    for pair in study.PAIRS:
        g, u = g_area.get(pair.treated, []), u_area.get(pair.treated, [])
        g_top = Counter(e.feature for e in g).most_common(1)
        u_top = Counter((round(e.lat, 2), round(e.lon, 2)) for e in u).most_common(1)
        out.append({"area": pair.treated,
                    "gdelt_share_at_top_place": round(g_top[0][1] / len(g), 4) if g else None,
                    "ucdp_share_at_top_place": round(u_top[0][1] / len(u), 4) if u else None,
                    "gdelt_cells_with_events": len({(math.floor(e.lon / 0.25), math.floor(e.lat / 0.25)) for e in g}),
                    "ucdp_cells_with_events": len({(math.floor(e.lon / 0.25), math.floor(e.lat / 0.25)) for e in u})})
    return out


def g3(gdelt_events, shapes: dict, local: Path) -> dict:
    by_area = ev.decisive_panel(gdelt_events, shapes, local, FIRST_SEASON, LAST_SEASON)
    for r in by_area:
        r["passes"] = ev.decisive_passes(r)
    passing = [r["area"] for r in by_area if r["passes"]]
    return {"by_area": by_area, "areas_passing": passing, "chance_hits": ev.chance_hits(by_area),
            "verdict": "no area shows a rain link in GDELT" if not passing
            else "a rain link in GDELT only, unverified: " + ", ".join(passing)}
