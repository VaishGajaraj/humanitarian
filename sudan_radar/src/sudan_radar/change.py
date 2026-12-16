"""Radar change detection: the two signals this project tests.

* Amplitude: a pixel-wise Welch t-test between a pre-event and a post-event stack
  of backscatter, in the spirit of the open PWTT method (Ballinger, 2024), which was
  validated only on cities. Burning a thatched roof and collapsing mud walls should
  change backscatter.
* Coherence: interferometric coherence over arid ground is high and stable, so a
  drop in coherence between pairs that span the event marks surface disturbance.
  This is the same signal Understory uses under forest canopy.

Inputs are plain arrays shaped (time, rows, cols) so the code is independent of how
the scenes were downloaded or co-registered.
"""

from __future__ import annotations

import numpy as np

_EPS = 1e-6
MIN_STABLE_COHERENCE = 0.4  # below this a pixel was not stable enough to judge


def to_db(amplitude_power: np.ndarray) -> np.ndarray:
    """Convert linear backscatter power to decibels, guarding against zeros."""

    return 10.0 * np.log10(np.clip(amplitude_power, _EPS, None))


def welch_t(pre: np.ndarray, post: np.ndarray) -> np.ndarray:
    """Per-pixel Welch t-statistic of post minus pre along the time axis.

    Both inputs are (time, rows, cols). NaNs (layover, no data) are ignored per pixel.
    Returns (rows, cols); NaN where either side has fewer than two valid samples.
    """

    _check_stack(pre, "pre")
    _check_stack(post, "post")
    if pre.shape[1:] != post.shape[1:]:
        raise ValueError("pre and post stacks must cover the same grid")

    n_pre = np.sum(np.isfinite(pre), axis=0)
    n_post = np.sum(np.isfinite(post), axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean_pre = np.nanmean(pre, axis=0)
        mean_post = np.nanmean(post, axis=0)
        var_pre = np.nanvar(pre, axis=0, ddof=1)
        var_post = np.nanvar(post, axis=0, ddof=1)
        stderr = np.sqrt(var_pre / n_pre + var_post / n_post)
        t = (mean_post - mean_pre) / np.maximum(stderr, _EPS)
    t[(n_pre < 2) | (n_post < 2)] = np.nan
    return t


def amplitude_change(pre_power: np.ndarray, post_power: np.ndarray) -> np.ndarray:
    """Absolute t-statistic of backscatter change, in dB. Higher means more change."""

    return np.abs(welch_t(to_db(pre_power), to_db(post_power)))


def coherence_drop(pre_coherence: np.ndarray, post_coherence: np.ndarray) -> np.ndarray:
    """How much coherence fell after the event, scaled by the pre-event stability.

    pre_coherence: pairs entirely before the event window.
    post_coherence: pairs that span or follow the event.
    Values are coherence magnitudes in [0, 1]. Returns (rows, cols); positive means
    coherence fell. A pixel that was never coherent before the event (vegetation,
    water) cannot show a drop, so it returns NaN instead of a misleading zero.
    """

    _check_stack(pre_coherence, "pre_coherence")
    _check_stack(post_coherence, "post_coherence")
    if pre_coherence.shape[1:] != post_coherence.shape[1:]:
        raise ValueError("pre and post coherence stacks must cover the same grid")
    for name, stack in (("pre_coherence", pre_coherence), ("post_coherence", post_coherence)):
        finite = stack[np.isfinite(stack)]
        if finite.size and (finite.min() < 0 or finite.max() > 1):
            raise ValueError(f"{name} must hold coherence magnitudes between 0 and 1")

    with np.errstate(invalid="ignore"):
        baseline = np.nanmean(pre_coherence, axis=0)
        after = np.nanmean(post_coherence, axis=0)
        drop = (baseline - after) / np.maximum(baseline, _EPS)
    drop[~(baseline >= MIN_STABLE_COHERENCE)] = np.nan
    return drop


def footprint_score(change_map: np.ndarray, mask: np.ndarray, *, percentile: float = 75.0) -> float:
    """Summarise a change map inside one settlement footprint.

    Uses a high percentile rather than the mean, because a village is often only
    partly burned and individual huts are smaller than one pixel.
    Returns NaN when the footprint has no valid pixels.
    """

    if change_map.shape != mask.shape:
        raise ValueError("mask must match the change map's shape")
    values = change_map[mask.astype(bool) & np.isfinite(change_map)]
    if values.size == 0:
        return float("nan")
    return float(np.percentile(values, percentile))


def background_corrected_score(
    change_map: np.ndarray,
    mask: np.ndarray,
    ring: np.ndarray,
    *,
    percentile: float = 75.0,
    min_ring_pixels: int = 20,
) -> float:
    """Footprint score minus the typical change in a ring of land around it.

    Exploratory, added by amendment 1 of docs/preregistration.md. Rain and growing
    vegetation change the whole scene, so a control village in the rainy season can
    score as high as a burned one. Subtracting the ring's median change removes what
    the village shares with its surroundings and keeps what is local to it.

    Known weakness: if the land around a village also burned, or is farmland that
    changes more than the village does, the correction removes real signal or adds
    false signal. Returns NaN when the ring has fewer than ``min_ring_pixels`` valid
    pixels.
    """

    if ring.shape != change_map.shape:
        raise ValueError("ring must match the change map's shape")
    ring_values = change_map[ring.astype(bool) & np.isfinite(change_map)]
    if ring_values.size < min_ring_pixels:
        return float("nan")
    return footprint_score(change_map, mask, percentile=percentile) - float(np.median(ring_values))


def _check_stack(stack: np.ndarray, name: str) -> None:
    if stack.ndim != 3:
        raise ValueError(f"{name} must be shaped (time, rows, cols); got {stack.shape}")
    if stack.shape[0] < 2:
        raise ValueError(f"{name} needs at least two acquisitions")
