"""Small statistics shared by the studies: difference in differences, bootstrap
intervals, rank correlation, within-group and two-way slopes, and a within-unit
permutation test. numpy only (the
permutation test needs only the standard library).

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
                       seed: int = 0, level: float = 0.95, shared_years: bool = False) -> tuple[float, float, float]:
    """Mean of several pairs' DiDs, with a percentile interval from resampling years
    with replacement within each period of each pair, independently per pair.

    Each item of ``pairs`` is (gap series, years before, years after).

    The default treats the pairs as unrelated. When pairs share a control area, or a year
    is odd everywhere at once, that makes the interval too narrow: in simulation with one
    control shared by three of five pairs and 9 to 18 years a side, the "95%" interval
    held the truth about 87% of the time. ``shared_years=True`` draws calendar years once
    per draw and uses them for every pair, which keeps those links. With so few years even
    that runs slightly narrow (about 93%)."""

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
    if shared_years:
        years = sorted({y for gap, before, after in pairs for y in [*before, *after] if y in gap})
        at = {y: k for k, y in enumerate(years)}
        sides = [tuple((np.array([at[y] for y in span if y in gap]), np.array([gap[y] for y in span if y in gap]))
                       for span in (before, after)) for gap, before, after in pairs]
        d = 0
        while d < draws:
            times = np.bincount(rng.integers(0, len(years), len(years)), minlength=len(years))
            if any(times[k].sum() == 0 for side in sides for k, _ in side):
                continue  # a draw with a period left empty has no before-and-after to compare
            values[d] = np.mean([np.average(post, weights=times[kb]) - np.average(pre, weights=times[ka])
                                 for (ka, pre), (kb, post) in sides])
            d += 1
        tail = (1 - level) / 2
        return estimate, float(np.quantile(values, tail)), float(np.quantile(values, 1 - tail))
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


def unit_differences(units: dict, *, min_each: int = 1) -> dict:
    """For each unit, mean value on treated days minus mean value on control days.

    ``units`` maps a unit key to a list of (treated: bool, value: float). Units with
    fewer than ``min_each`` treated or control values are left out."""

    out = {}
    for key, obs in units.items():
        t = [v for flag, v in obs if flag]
        c = [v for flag, v in obs if not flag]
        if len(t) >= min_each and len(c) >= min_each:
            # Rounded so that a difference that is really zero is exactly zero: summing the
            # same values in another order leaves float noise (about 1e-17), and a median
            # sitting on many such near-ties would otherwise move with the noise and the
            # permutation p would measure the noise.
            out[key] = round(sum(t) / len(t) - sum(c) / len(c), 12) + 0.0
    return out


def median(values) -> float:
    v = sorted(values)
    if not v:
        return float("nan")
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2


def within_unit_permutation(units: dict, *, draws: int = 5000, seed: int = 0,
                            min_each: int = 1) -> tuple[float, float, int]:
    """One-sided test that treated days run lower than control days within units.

    The statistic is the median over units of (treated mean minus control mean). Each
    draw shuffles the treated/control labels among each unit's own days, keeping how
    many of each it has, so anything fixed about a unit (where it is, what watches it)
    cancels. Returns (observed median, p value for a median this low or lower, units)."""

    import random

    diffs = unit_differences(units, min_each=min_each)
    keep = {k: units[k] for k in diffs}
    observed = median(diffs.values())
    rng = random.Random(seed)
    lower = 0
    for _ in range(draws):
        shuffled = {}
        for key, obs in keep.items():
            flags = [f for f, _ in obs]
            rng.shuffle(flags)
            shuffled[key] = [(f, v) for f, (_, v) in zip(flags, obs)]
        if median(unit_differences(shuffled, min_each=min_each).values()) <= observed:
            lower += 1
    return observed, (lower + 1) / (draws + 1), len(diffs)


def _demean_by(values, groups):
    import numpy as np

    values = np.asarray(values, dtype=float)
    out = values.copy()
    for g in sorted(set(groups)):
        mask = np.array([x == g for x in groups])
        out[mask] -= values[mask].mean()
    return out


def within_slope(y, x, groups) -> float:
    """Least-squares slope of y on x with a fixed effect per group."""

    import numpy as np

    yd, xd = _demean_by(y, groups), _demean_by(x, groups)
    return float(np.dot(xd, yd) / np.dot(xd, xd))


def permutation_within(y, x, groups, *, draws: int = 5000, seed: int = 0) -> tuple[float, float]:
    """The within-group slope and a one-sided p-value: the share of draws, shuffling x
    within each group, whose slope is at least the observed one."""

    import numpy as np

    rng = np.random.default_rng(seed)
    x = np.asarray(x, dtype=float)
    groups = list(groups)
    observed = within_slope(y, x, groups)
    index = {g: np.flatnonzero(np.array([h == g for h in groups])) for g in sorted(set(groups))}
    hits = 0
    for _ in range(draws):
        shuffled = x.copy()
        for members in index.values():
            shuffled[members] = rng.permutation(x[members])
        hits += within_slope(y, shuffled, groups) >= observed
    return observed, (hits + 1) / (draws + 1)  # the observed order counts as one draw, so p is never 0


def two_way_slope(y, x) -> float:
    """Slope of y on x with unit and period fixed effects, for balanced arrays
    shaped [unit, period]."""

    import numpy as np

    def demean(a):
        return a - a.mean(axis=1, keepdims=True) - a.mean(axis=0, keepdims=True) + a.mean()

    yd, xd = demean(np.asarray(y, dtype=float)), demean(np.asarray(x, dtype=float))
    return float((xd * yd).sum() / (xd * xd).sum())


def two_way_bootstrap(y, x, *, draws: int = 1000, seed: int = 0, level: float = 0.95,
                      periods: bool = False, blocks=None) -> tuple[float, float, float]:
    """two_way_slope with an interval from resampling whole units (rows). With
    ``periods=True`` whole periods (columns) are resampled too, in the same draw, which
    allows for shocks shared by all units in a period (a wider, more honest interval
    when periods are few and units move together).

    ``blocks`` gives one label per unit (for example a 1 x 1 degree square for each grid
    cell). Whole blocks are then drawn with replacement, and every unit of a drawn block
    comes along, so neighbouring units that move together are not counted as
    independent evidence.

    Resampling units and periods together is cautious: where most of the scatter is
    unshared noise the interval is wider than it needs to be (simulated coverage 99% or
    more at 60 units by 26 periods). So "includes zero" is weak evidence of no link, and
    fewer than 5% of such intervals will exclude zero by chance."""

    import numpy as np

    y, x = np.asarray(y, dtype=float), np.asarray(x, dtype=float)
    rng = np.random.default_rng(seed)
    estimate = two_way_slope(y, x)
    members = None
    if blocks is not None:
        if len(blocks) != y.shape[0]:
            raise ValueError("blocks needs one label per unit (row)")
        labels = sorted(set(blocks))
        members = [np.flatnonzero(np.asarray([b == label for b in blocks])) for label in labels]
    found = []
    for _ in range(draws):
        if members is None:
            rows = rng.integers(0, y.shape[0], y.shape[0])
        else:
            rows = np.concatenate([members[k] for k in rng.integers(0, len(members), len(members))])
        if periods:
            cols = rng.integers(0, y.shape[1], y.shape[1])
            value = two_way_slope(y[np.ix_(rows, cols)], x[np.ix_(rows, cols)])
        else:
            value = two_way_slope(y[rows], x[rows])
        if np.isfinite(value):
            found.append(value)
    lo, hi = np.quantile(found, [(1 - level) / 2, 1 - (1 - level) / 2])
    return estimate, float(lo), float(hi)


def period_permutation(y, x, *, draws: int = 1000, seed: int = 0) -> tuple[float, float]:
    """Placebo for two_way_slope on [unit, period] arrays: reorder the periods of x
    (the same reordering for every unit, so each period's map stays whole), refit, and
    return (observed slope, two-sided p), p being the share of draws at least as far from
    zero as the observed slope."""

    import numpy as np

    y, x = np.asarray(y, dtype=float), np.asarray(x, dtype=float)
    rng = np.random.default_rng(seed)
    observed = two_way_slope(y, x)
    hits = 0
    for _ in range(draws):
        value = two_way_slope(y, x[:, rng.permutation(x.shape[1])])
        hits += abs(value) >= abs(observed)
    return observed, (hits + 1) / (draws + 1)  # the observed order counts as one draw, so p is never 0


def residualize_panel(a, *, unit_trends: bool = False, t=None, tol: float = 1e-10, max_iter: int = 10_000):
    """Remove unit and period fixed effects (and, with ``unit_trends``, a separate
    straight-line trend in ``t`` for every unit) from a balanced [unit, period] array, by
    alternating projections until the largest change is below ``tol``."""

    import numpy as np

    r = np.asarray(a, dtype=float).copy()
    if not unit_trends:
        return r - r.mean(axis=1, keepdims=True) - r.mean(axis=0, keepdims=True) + r.mean()
    t = np.arange(r.shape[1], dtype=float) if t is None else np.asarray(t, dtype=float)
    design = np.column_stack([np.ones_like(t), t])
    project = design @ np.linalg.pinv(design)  # projection onto intercept + trend, per unit
    for _ in range(max_iter):
        before = r.copy()
        r = r - r @ project.T  # each unit's own intercept and trend
        r = r - r.mean(axis=0, keepdims=True)  # period effects
        if np.max(np.abs(r - before)) < tol:
            break
    return r


def panel_slopes(y, xs, *, unit_trends: bool = False, t=None):
    """Least-squares coefficients of y on several regressors xs (each [unit, period]),
    entered together, after residualize_panel on every array."""

    import numpy as np

    yr = residualize_panel(y, unit_trends=unit_trends, t=t).ravel()
    X = np.column_stack([residualize_panel(x, unit_trends=unit_trends, t=t).ravel() for x in xs])
    coef, *_ = np.linalg.lstsq(X, yr, rcond=None)
    return coef


def panel_bootstrap(y, xs, *, unit_trends: bool = False, t=None, blocks=None, periods: bool = True,
                    draws: int = 1000, seed: int = 0, level: float = 0.95):
    """panel_slopes with intervals from resampling whole blocks of units (or single units
    when ``blocks`` is None) and, with ``periods``, whole periods; a drawn period keeps
    its own ``t`` so unit trends stay on the original time axis. Returns a list of
    (estimate, low, high), one per regressor. The intervals are cautious in the same way as
    ``two_way_bootstrap`` with ``periods=True``."""

    import numpy as np

    y = np.asarray(y, dtype=float)
    xs = [np.asarray(x, dtype=float) for x in xs]
    t = np.arange(y.shape[1], dtype=float) if t is None else np.asarray(t, dtype=float)
    rng = np.random.default_rng(seed)
    estimate = panel_slopes(y, xs, unit_trends=unit_trends, t=t)
    if blocks is None:
        members = [np.array([k]) for k in range(y.shape[0])]
    else:
        if len(blocks) != y.shape[0]:
            raise ValueError("blocks needs one label per unit (row)")
        members = [np.flatnonzero(np.asarray([b == label for b in blocks])) for label in sorted(set(blocks))]
    found = []
    for _ in range(draws):
        rows = np.concatenate([members[k] for k in rng.integers(0, len(members), len(members))])
        cols = rng.integers(0, y.shape[1], y.shape[1]) if periods else np.arange(y.shape[1])
        cols = np.sort(cols)
        value = panel_slopes(y[np.ix_(rows, cols)], [x[np.ix_(rows, cols)] for x in xs],
                             unit_trends=unit_trends, t=t[cols])
        if np.all(np.isfinite(value)):
            found.append(value)
    found = np.array(found)
    lo = np.quantile(found, (1 - level) / 2, axis=0)
    hi = np.quantile(found, 1 - (1 - level) / 2, axis=0)
    return [(float(e), float(a), float(b)) for e, a, b in zip(estimate, lo, hi)]



def detrend(y):
    """Residuals of ``y`` after a least-squares straight line on its position (NaN kept)."""

    import numpy as np

    y = np.asarray(y, dtype=float)
    t = np.arange(y.size, dtype=float)
    ok = np.isfinite(y)
    out = np.full(y.size, np.nan)
    if ok.sum() >= 2:
        slope, intercept = np.polyfit(t[ok], y[ok], 1)
        out[ok] = y[ok] - (slope * t[ok] + intercept)
    return out


def moving_block_indexes(n: int, block: int, rng):
    """One circular moving-block resample of positions 0..n-1 (blocks of ``block``)."""

    import numpy as np

    starts = rng.integers(0, n, -(-n // block))
    return (starts[:, None] + np.arange(block)[None, :]).ravel()[:n] % n


def block_bootstrap_corr(x, y, *, block: int = 12, draws: int = 1000, seed: int = 0, level: float = 0.95,
                         stat=None) -> tuple[float, float, float]:
    """A paired statistic (Spearman by default) of two series with an interval from
    circular moving-block resampling, which keeps the dependence within each block."""

    import numpy as np

    stat = stat or spearman
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.shape != y.shape:
        raise ValueError("x and y need the same length")
    rng = np.random.default_rng(seed)
    estimate = stat(x, y)
    values = []
    for _ in range(draws):
        k = moving_block_indexes(x.size, block, rng)
        v = stat(x[k], y[k])
        if np.isfinite(v):
            values.append(v)
    if not values:  # e.g. a series with no variation at all
        return float(estimate), float("nan"), float("nan")
    tail = (1 - level) / 2
    return float(estimate), float(np.quantile(values, tail)), float(np.quantile(values, 1 - tail))
