"""Pieces of the real-radar test (hypothesis 2) that need no network.

Everything that reads scenes, masks or outlines lives in ``scripts/run_h2.py``. What
is here is the bookkeeping that decides the result, kept small and tested: the FAO
truth, the orbit and scene choice fixed by amendment 1, and the state-level scoring.
Nothing here holds or prints a location.
"""

from __future__ import annotations

import csv
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

from .evaluate import calibrate_threshold, planted_share
from .signals import _ranks

H2_STATES = ("North Darfur", "West Darfur", "South Darfur", "Central Darfur", "East Darfur")
H2_YEARS = (2019, 2020, 2021)
REFERENCE_SHARE = 0.5
MIN_SCENES = 6


def load_truth(path: Path, *, sector: str = "traditional") -> dict[tuple[str, int], float]:
    """(state, first year of season) -> sorghum plus millet harvested area, thousand ha.

    Rows not marked as summing to their printed total are skipped.
    """

    truth: dict[tuple[str, int], float] = {}
    with open(path, newline="") as handle:
        rows = csv.DictReader(line for line in handle if not line.startswith("#"))
        for row in rows:
            if row["sector"] != sector or row["sums_to_total"] != "yes":
                continue
            year = int(row["season"].split("/")[0])
            truth[(row["state"], year)] = float(row["sorghum_kha"]) + float(row["millet_kha"])
    return truth


def truth_changes(truth: Mapping[tuple[str, int], float], states: Sequence[str], years: Sequence[int]) -> dict[tuple[str, int], float]:
    """(state, later year) -> relative change in harvested area from the year before."""

    changes = {}
    for state in states:
        for before, after in zip(years, years[1:]):
            a, b = truth[(state, before)], truth[(state, after)]
            changes[(state, after)] = (b - a) / a
    return changes


def choose_orbit(scenes_by_year: Mapping[int, Sequence]) -> int | None:
    """The relative orbit with the most scenes over all years, if it has enough every year.

    ``scenes_by_year`` maps year -> scenes with a ``path`` (relative orbit). Ties go to
    the lower orbit number so the choice never depends on search order.
    """

    totals: dict[int, int] = {}
    for scenes in scenes_by_year.values():
        for scene in scenes:
            if scene.path is not None:
                totals[scene.path] = totals.get(scene.path, 0) + 1
    if not totals:
        return None
    best = min(totals, key=lambda o: (-totals[o], o))
    # The best orbit must have enough scenes in every year, or the square is dropped.
    enough = all(sum(1 for s in scenes if s.path == best) >= MIN_SCENES for scenes in scenes_by_year.values())
    return best if enough else None


def even_pick(items: Sequence, n: int) -> list:
    """``n`` items spread evenly through ``items`` (already in date order)."""

    if n <= 0 or n > len(items):
        raise ValueError("n must be between 1 and the number of items")
    if n == len(items):
        return list(items)
    positions = np.round(np.linspace(0, len(items) - 1, n)).astype(int)
    return [items[i] for i in positions]


def equal_scenes(scenes_by_year: Mapping[int, Sequence], orbit: int) -> dict[int, list]:
    """Per year, the same number of scenes on ``orbit``: the smallest year's count."""

    on_orbit = {year: sorted((s for s in scenes if s.path == orbit), key=lambda s: s.acquired) for year, scenes in scenes_by_year.items()}
    n = min(len(scenes) for scenes in on_orbit.values())
    return {year: even_pick(scenes, n) for year, scenes in on_orbit.items()}


def state_shares(cv_by_year: Mapping[int, np.ndarray], reference_year: int) -> dict[int, float]:
    """Estimated share per year against a threshold set on the reference year.

    The threshold puts ``REFERENCE_SHARE`` of the reference year's pixels above it, so
    the reference year scores 0.5 by construction and later years show the change.
    """

    threshold = calibrate_threshold(np.asarray(cv_by_year[reference_year]), REFERENCE_SHARE)
    return {year: planted_share(np.asarray(values), threshold) for year, values in cv_by_year.items()}


def score_h2(
    shares: Mapping[str, Mapping[int, float]], changes: Mapping[tuple[str, int], float], years: Sequence[int]
) -> dict:
    """Direction agreement over all state-year pairs, plus a rank correlation per change.

    A state missing from ``shares`` is left out and counted in ``states_missing``.
    """

    pairs = []
    for (state, after), true_change in sorted(changes.items()):
        if state not in shares:
            continue
        before = years[years.index(after) - 1]
        est_change = shares[state][after] - shares[state][before]
        pairs.append((state, after, true_change, est_change))
    agree = [np.sign(t) == np.sign(e) for _, _, t, e in pairs]
    per_change = {}
    for after in years[1:]:
        rows = [(t, e) for _, a, t, e in pairs if a == after]
        per_change[after] = _spearman([t for t, _ in rows], [e for _, e in rows]) if len(rows) >= 3 else float("nan")
    states_scored = {state for state, *_ in pairs}
    return {
        "pairs": len(pairs),
        "agree": int(sum(agree)),
        "direction_agreement": float(np.mean(agree)) if pairs else float("nan"),
        "passes": bool(pairs) and float(np.mean(agree)) >= 0.7,
        "rank_correlation_by_change": per_change,
        "states_missing": sorted(set(s for s, _ in changes) - states_scored),
        "rows": [
            {"state": s, "year": a, "fao_change": round(t, 3), "estimated_change": round(e, 3), "same_direction": bool(np.sign(t) == np.sign(e))}
            for s, a, t, e in pairs
        ],
    }


def _spearman(a: Sequence[float], b: Sequence[float]) -> float:
    ra, rb = _ranks(np.asarray(a, dtype=float)), _ranks(np.asarray(b, dtype=float))
    if np.std(ra) == 0 or np.std(rb) == 0:
        return float("nan")
    return float(np.corrcoef(ra, rb)[0, 1])
