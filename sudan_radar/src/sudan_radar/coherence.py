"""Interferometric coherence from two co-registered complex images.

NISAR's ready-made coherence (GUNW) is 80 m per pixel, too coarse for a village. Its
geocoded SLCs (GSLC) are 5 m to 10 m, so coherence can be estimated here at village
scale. This assumes the two GSLCs share a grid and that topographic phase has already
been compensated, so an interferogram is a plain product of one image and the
conjugate of the other. Label: likely, from the GSLC product description; to be
confirmed on a real pair.

The estimator is the usual windowed one:

    |sum(a * conj(b))| / sqrt(sum(|a|^2) * sum(|b|^2))

over a square window. It is biased upward when the window is small, so the same
window must be used for every pair in a comparison.
"""

from __future__ import annotations

import numpy as np


def coherence_from_slc(first: np.ndarray, second: np.ndarray, *, window: int = 5) -> np.ndarray:
    """Coherence magnitude in [0, 1] per pixel. NaN where too little of the window is valid."""

    if first.shape != second.shape or first.ndim != 2:
        raise ValueError("both images must be 2D and the same shape")
    if window < 3 or window % 2 == 0:
        raise ValueError("window must be an odd number of at least 3 pixels")

    valid = np.isfinite(first) & np.isfinite(second)
    a = np.where(valid, first, 0).astype(np.complex128)
    b = np.where(valid, second, 0).astype(np.complex128)

    cross = _box_sum(a * np.conj(b), window)
    power_a = _box_sum(np.abs(a) ** 2, window).real
    power_b = _box_sum(np.abs(b) ** 2, window).real
    count = _box_sum(valid.astype(np.float64), window).real

    with np.errstate(invalid="ignore", divide="ignore"):
        gamma = np.abs(cross) / np.sqrt(power_a * power_b)
    gamma = np.clip(gamma, 0.0, 1.0)
    gamma[(count < (window * window) / 2.0) | ~np.isfinite(gamma)] = np.nan
    return gamma.astype(np.float32)


def _box_sum(values: np.ndarray, window: int) -> np.ndarray:
    """Sum over a centred square window, with zero padding at the edges."""

    half = window // 2
    padded = np.pad(values, half)
    table = np.cumsum(np.cumsum(padded, axis=0), axis=1)
    table = np.pad(table, ((1, 0), (1, 0)))
    rows, cols = values.shape
    return (
        table[window : window + rows, window : window + cols]
        - table[:rows, window : window + cols]
        - table[window : window + rows, :cols]
        + table[:rows, :cols]
    )
