"""Small statistics shared by the studies: difference in differences, bootstrap
intervals, and rank correlation. numpy only."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DiD:
    treated_before: float
    treated_after: float
    control_before: float
    control_after: float

    @property
    def estimate(self) -> float:
        return (self.treated_after - self.treated_before) - (self.control_after - self.control_before)


def did(treated: dict[int, float], control: dict[int, float], onset: int, *,
        before: range | None = None, after: range | None = None) -> DiD:
    """Difference in differences of yearly values around an onset year.

    ``treated`` and ``control`` map year to value. Only years present in both count.
    ``before`` defaults to every shared year before the onset, ``after`` to every
    shared year from the onset on."""

    import numpy as np

    years = sorted(set(treated) & set(control))
    pre = [y for y in years if y < onset and (before is None or y in before)]
    post = [y for y in years if y >= onset and (after is None or y in after)]
    if not pre or not post:
        raise ValueError("need shared years both before and after the onset")
    mean = lambda d, ys: float(np.nanmean([d[y] for y in ys]))  # noqa: E731
    return DiD(mean(treated, pre), mean(treated, post), mean(control, pre), mean(control, post))


def bootstrap_did(treated: dict[int, float], control: dict[int, float], onset: int, *, draws: int = 2000,
                  seed: int = 0, level: float = 0.95) -> tuple[float, float, float]:
    """Estimate and percentile interval, resampling years within each period (the pair
    of treated and control values for a year is kept together)."""

    import numpy as np

    rng = np.random.default_rng(seed)
    years = sorted(set(treated) & set(control))
    pre = np.array([y for y in years if y < onset])
    post = np.array([y for y in years if y >= onset])
    gap = {y: treated[y] - control[y] for y in years}
    estimate = float(np.mean([gap[y] for y in post]) - np.mean([gap[y] for y in pre]))
    values = np.empty(draws)
    for d in range(draws):
        a = rng.choice(post, size=post.size, replace=True)
        b = rng.choice(pre, size=pre.size, replace=True)
        values[d] = np.mean([gap[y] for y in a]) - np.mean([gap[y] for y in b])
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
        r = np.empty_like(order, dtype=float)
        r[order] = np.arange(v.size)
        # average ranks for ties
        _, inverse, counts = np.unique(v, return_inverse=True, return_counts=True)
        sums = np.bincount(inverse, weights=r)
        return (sums / counts)[inverse]

    rx, ry = ranks(x), ranks(y)
    return float(np.corrcoef(rx, ry)[0, 1])
