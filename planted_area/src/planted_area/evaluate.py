"""How well a signal separates planted from unplanted land, and whether it tracks change.

Two questions an investigator would ask:

1. Pixel by pixel, does the score rank planted fields above everything else? (AUC)
2. For an area, does the estimated planted share move the way the true share moved
   between a reference season and a later one? This is what a famine analyst would
   use, so it is the headline.

Thresholds are calibrated on a reference season only (for real data: a pre-war year
with an accepted estimate) and then frozen, never refit on the season being judged.
"""

from __future__ import annotations

from collections.abc import Mapping

import numpy as np

from .signals import _ranks

MIN_PIXELS_PER_AREA = 200  # areas smaller than this are not reported


def auc(scores: np.ndarray, planted: np.ndarray) -> float:
    """Chance that a planted pixel outscores an unplanted one; ties count half."""

    valid = np.isfinite(scores)
    s, y = scores[valid], planted[valid].astype(bool)
    n_pos, n_neg = int(y.sum()), int((~y).sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = _ranks(s)
    return float((ranks[y].sum() - n_pos * (n_pos - 1) / 2) / (n_pos * n_neg))


def calibrate_threshold(scores: np.ndarray, planted_share: float) -> float:
    """The score above which ``planted_share`` of valid pixels fall."""

    if not 0.0 < planted_share < 1.0:
        raise ValueError("planted_share must be between 0 and 1")
    valid = scores[np.isfinite(scores)]
    if valid.size == 0:
        raise ValueError("no valid scores to calibrate on")
    return float(np.quantile(valid, 1.0 - planted_share))


def planted_share(scores: np.ndarray, threshold: float) -> float:
    valid = scores[np.isfinite(scores)]
    return float(np.mean(valid > threshold)) if valid.size else float("nan")


def change_tracking(
    reference: Mapping[str, tuple[float, float]], later: Mapping[str, tuple[float, float]]
) -> dict[str, float]:
    """Compare true and estimated change in planted share across areas.

    Each mapping is area -> (true share, estimated share). Returns the mean absolute
    error of the estimated change, the share of areas where the estimate moved in
    the same direction as the truth, and the correlation of estimated with true
    change across areas (NaN with fewer than three areas or no spread).
    """

    areas = sorted(set(reference) & set(later))
    if not areas:
        raise ValueError("no areas in common")
    true_change = np.array([later[a][0] - reference[a][0] for a in areas])
    est_change = np.array([later[a][1] - reference[a][1] for a in areas])
    same = np.sign(true_change) == np.sign(est_change)
    if len(areas) >= 3 and np.std(true_change) > 0 and np.std(est_change) > 0:
        correlation = float(np.corrcoef(true_change, est_change)[0, 1])
    else:
        correlation = float("nan")
    return {
        "areas": len(areas),
        "change_mae": float(np.mean(np.abs(est_change - true_change))),
        "direction_agreement": float(np.mean(same)),
        "change_correlation": correlation,
    }
