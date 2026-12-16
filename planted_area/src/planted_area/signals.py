"""Two radar signals for "was this field planted this season?".

* ``season_cv``: the coefficient of variation of VH backscatter over the growing
  season. This is the signal in NISAR's own cropland-area algorithm (adapted to
  Sentinel-1 by Sharp and others, Remote Sensing 17, 1094, 2025): a crop grows from
  bare soil to a full canopy and back, so its backscatter varies a lot. Its known
  weakness is grassland, which also greens with the rains.
* ``sowing_dip``: a short, sharp drop in interferometric coherence early in the
  season. Ploughing or digging rearranges the soil between two passes, so the pair
  that spans it loses coherence, and the next pair partly recovers before the crop
  closes over. Grass greening lowers coherence too, but gradually. So the signal is
  the depth of the dip below its neighbours, not the level.

Both take plain arrays with time on the first axis, so they work on Sentinel-1 or
NISAR stacks alike. Label for the sowing-dip idea: likely, from radar physics; it has
not been tested on Sudanese fields, and hand sowing without ploughing (common on
small rain-fed farms) may leave little trace.
"""

from __future__ import annotations

import warnings

import numpy as np

_EPS = 1e-12


def season_cv(vh_power: np.ndarray) -> np.ndarray:
    """Coefficient of variation of linear VH backscatter along axis 0. NaNs ignored."""

    _check(vh_power, "vh_power", minimum=3)
    with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # all-NaN pixels become NaN below
        mean = np.nanmean(vh_power, axis=0)
        std = np.nanstd(vh_power, axis=0, ddof=1)
        cv = std / np.maximum(mean, _EPS)
    cv[np.sum(np.isfinite(vh_power), axis=0) < 3] = np.nan
    return cv


def sowing_dip(coherence: np.ndarray, *, window: slice | None = None) -> np.ndarray:
    """Deepest drop of a coherence pair below the mean of its two neighbours.

    ``coherence`` is (pairs, ...) for consecutive pairs in time order. ``window``
    limits which pairs may hold the dip (the early season, before a crop closes over);
    it indexes the pairs, and neighbours outside it are still used. Positive values
    mean a transient drop. Returns NaN where no pair in the window has both neighbours.
    """

    _check(coherence, "coherence", minimum=3)
    finite = coherence[np.isfinite(coherence)]
    if finite.size and (finite.min() < 0 or finite.max() > 1):
        raise ValueError("coherence must hold magnitudes between 0 and 1")
    neighbours = (coherence[:-2] + coherence[2:]) / 2.0
    depth = neighbours - coherence[1:-1]  # index i here is pair i + 1
    centre = np.arange(1, coherence.shape[0] - 1)
    if window is not None:
        keep = np.isin(centre, np.arange(coherence.shape[0])[window])
        depth = depth[keep]
    if depth.shape[0] == 0:
        return np.full(coherence.shape[1:], np.nan)
    with np.errstate(invalid="ignore"):
        all_nan = np.all(~np.isfinite(depth), axis=0)
        filled = np.where(np.isfinite(depth), depth, -np.inf)
        result = np.array(np.max(filled, axis=0), dtype=float)
    result[all_nan] = np.nan
    return result


def combined_score(*scores: np.ndarray) -> np.ndarray:
    """Average of each score's rank among all valid pixels, scaled to [0, 1].

    Ranks put signals with different units on one scale without fitting weights to
    the data. NaN where any input is NaN.
    """

    if not scores:
        raise ValueError("pass at least one score")
    shape = scores[0].shape
    if any(score.shape != shape for score in scores):
        raise ValueError("scores must share a shape")
    valid = np.all([np.isfinite(score) for score in scores], axis=0)
    total = np.zeros(shape)
    for score in scores:
        total[valid] += _ranks(score[valid])
    result = np.full(shape, np.nan)
    count = int(valid.sum())
    if count:
        result[valid] = total[valid] / (len(scores) * max(count - 1, 1))
    return result


def _ranks(values: np.ndarray) -> np.ndarray:
    """Ranks from 0, ties given their average rank."""

    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(values.size)
    ranks[order] = np.arange(values.size)
    unique, inverse = np.unique(values, return_inverse=True)
    if unique.size != values.size:
        sums = np.bincount(inverse, weights=ranks)
        counts = np.bincount(inverse)
        ranks = (sums / counts)[inverse]
    return ranks


def _check(stack: np.ndarray, name: str, *, minimum: int) -> None:
    if stack.ndim < 1 or stack.shape[0] < minimum:
        raise ValueError(f"{name} needs at least {minimum} acquisitions on axis 0")
