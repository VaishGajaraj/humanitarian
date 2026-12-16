"""Date-by-date contrast between a village and its own surroundings (amendment 5).

The first real run compared one stack of scenes before a burning with one stack after
it. In North Darfur the after-stack fell in the early rains, and the year itself moved
the score as much as anything else. This module asks a narrower question that rain and
year should not answer: on each date, how much brighter or darker is the village than
the land around it, and does that contrast step up or down part-way through the dry
months?

Everything here works on small numbers per date, never on coordinates.
"""

from __future__ import annotations

import math
from datetime import date
from typing import Sequence

import numpy as np

MIN_FOOTPRINT_PIXELS = 5
MIN_RING_PIXELS = 20


def local_contrast_db(layer: np.ndarray, footprint: np.ndarray, ring: np.ndarray) -> float:
    """Median backscatter in the footprint minus median in the ring, in dB, for one date.

    ``layer`` is linear power (as Planetary Computer's RTC delivers it). Pixels that are
    not finite or not positive are ignored. Returns NaN when either area has too few
    valid pixels.
    """

    if not (layer.shape == footprint.shape == ring.shape):
        raise ValueError("layer, footprint and ring must have the same shape")
    valid = np.isfinite(layer) & (layer > 0)
    inside = layer[footprint.astype(bool) & valid]
    around = layer[ring.astype(bool) & valid]
    if inside.size < MIN_FOOTPRINT_PIXELS or around.size < MIN_RING_PIXELS:
        return float("nan")
    return float(np.median(10.0 * np.log10(inside)) - np.median(10.0 * np.log10(around)))


def select_series(
    dates: Sequence[date], split_from: date, series_end: date, *, before: int = 4
) -> list[int]:
    """Indices of the dates to use: the last ``before`` dates earlier than ``split_from``,
    then every date from ``split_from`` to ``series_end`` inclusive, oldest first.

    A fixed number of earlier dates keeps the burned and control classes comparable when
    one year was imaged more often than another (2024 had fewer passes than 2020-21).
    """

    if before < 1:
        raise ValueError("before must be at least 1")
    order = sorted(range(len(dates)), key=lambda i: dates[i])
    earlier = [i for i in order if dates[i] < split_from][-before:]
    later = [i for i in order if split_from <= dates[i] <= series_end]
    return earlier + later


def welch_t_1d(first: Sequence[float], second: Sequence[float]) -> float:
    """Welch's t for two small samples (second minus first). NaN if either has under two values
    or both have no spread."""

    a = np.asarray(first, dtype=float)
    b = np.asarray(second, dtype=float)
    if a.size < 2 or b.size < 2:
        return float("nan")
    spread = a.var(ddof=1) / a.size + b.var(ddof=1) / b.size
    if spread <= 0:
        return float("nan")
    return float((b.mean() - a.mean()) / math.sqrt(spread))


def max_split_t(dates: Sequence[date], values: Sequence[float], split_from: date, *, min_side: int = 2) -> float:
    """The largest |Welch t| over every way of cutting the series into before and after,
    where the first after-date is on or after ``split_from`` and each side keeps at least
    ``min_side`` dates. NaN values are dropped first. NaN if no cut is possible.

    Taking the maximum means nobody has to know the day each village burned, only the
    window. It inflates the score for every series alike, so it is only meaningful
    against controls cut the same way.
    """

    pairs = sorted((d, v) for d, v in zip(dates, values) if not math.isnan(v))
    best = float("nan")
    for cut in range(min_side, len(pairs) - min_side + 1):
        if pairs[cut][0] < split_from:
            continue
        t = abs(welch_t_1d([v for _, v in pairs[:cut]], [v for _, v in pairs[cut:]]))
        if not math.isnan(t) and (math.isnan(best) or t > best):
            best = t
    return best


def end_minus_start(values: Sequence[float], *, before: int = 4, last: int = 2) -> float:
    """Mean of the last ``last`` values minus mean of the first ``before`` values, NaNs dropped
    within each part. Signed: negative means the village got darker relative to its
    surroundings. NaN if either part is empty."""

    head = [v for v in values[:before] if not math.isnan(v)]
    tail = [v for v in values[before:][-last:] if not math.isnan(v)]
    if not head or not tail:
        return float("nan")
    return float(np.mean(tail) - np.mean(head))
