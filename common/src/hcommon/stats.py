"""Small statistics shared by the studies: difference in differences, bootstrap
intervals, and rank correlation. numpy only.

A difference in differences here is computed on yearly values of a treated and a
control area: the gap (treated minus control) after an onset, minus the gap before it.
The periods are given as explicit lists of years, so a study can leave a transition
year out of both.
"""

from __future__ import annotations


def gap_series(treated: dict[int, float], control: dict[int, float]) -> dict[int, float]:
    """Treated minus control, for years both have a finite value."""

    import math

    return {y: treated[y] - control[y] for y in sorted(set(treated) & set(control))
            if not (math.isnan(treated[y]) or math.isnan(control[y]))}


def did(gap: dict[int, float], before: list[int], after: list[int]) -> float:
    """Mean gap over ``after`` minus mean gap over ``before`` (years missing from the
    gap are skipped)."""

    pre = [gap[y] for y in before if y in gap]
    post = [gap[y] for y in after if y in gap]
    if not pre or not post:
        raise ValueError("need values both before and after")
    return sum(post) / len(post) - sum(pre) / len(pre)


def bootstrap_mean_did(pairs: list[tuple[dict[int, float], list[int], list[int]]], *, draws: int = 2000,
                       seed: int = 0, level: float = 0.95) -> tuple[float, float, float]:
    """Mean of several pairs' DiDs, with a percentile interval from resampling years
    with replacement within each period of each pair, independently per pair.

    Each item of ``pairs`` is (gap series, years before, years after)."""

    import numpy as np

    rng = np.random.default_rng(seed)
    prepared = []
    for gap, before, after in pairs:
        pre = np.array([gap[y] for y in before if y in gap], dtype=float)
        post = np.array([gap[y] for y in after if y in gap], dtype=float)
        if pre.size == 0 or post.size == 0:
            raise ValueError("need values both before and after in every pair")
        prepared.append((pre, post))
    estimate = float(np.mean([post.mean() - pre.mean() for pre, post in prepared]))
    values = np.empty(draws)
    for d in range(draws):
        values[d] = np.mean([rng.choice(post, post.size).mean() - rng.choice(pre, pre.size).mean()
                             for pre, post in prepared])
    tail = (1 - level) / 2
    return estimate, float(np.quantile(values, tail)), float(np.quantile(values, 1 - tail))


def spearman(x, y) -> float:
    """Spearman rank correlation, ignoring pairs with a NaN. Ties get average ranks."""

    import numpy as np

    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = ~(np.isnan(x) | np.isnan(y))
    x, y = x[ok], y[ok]
    if x.size < 3:
        return float("nan")

    def ranks(v):
        order = v.argsort(kind="mergesort")
        r = np.empty(v.size, dtype=float)
        r[order] = np.arange(v.size)
        _, inverse, counts = np.unique(v, return_inverse=True, return_counts=True)
        sums = np.bincount(inverse, weights=r)
        return (sums / counts)[inverse]

    return float(np.corrcoef(ranks(x), ranks(y))[0, 1])
