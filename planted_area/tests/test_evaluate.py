import numpy as np
import pytest

from planted_area.evaluate import auc, calibrate_threshold, change_tracking, planted_share


def test_auc_perfect_random_and_ties():
    planted = np.array([True, True, False, False])
    assert auc(np.array([3.0, 4.0, 1.0, 2.0]), planted) == pytest.approx(1.0)
    assert auc(np.array([1.0, 2.0, 3.0, 4.0]), planted) == pytest.approx(0.0)
    assert auc(np.ones(4), planted) == pytest.approx(0.5)
    assert np.isnan(auc(np.ones(2), np.array([True, True])))


def test_calibration_hits_the_reference_share_and_is_then_frozen():
    rng = np.random.default_rng(0)
    scores = rng.random(10_000)
    threshold = calibrate_threshold(scores, 0.3)
    assert planted_share(scores, threshold) == pytest.approx(0.3, abs=0.01)
    assert planted_share(scores * 0.5, threshold) < 0.05  # a later season is not refit
    with pytest.raises(ValueError):
        calibrate_threshold(scores, 1.0)


def test_change_tracking():
    reference = {"a": (0.4, 0.35), "b": (0.3, 0.3), "c": (0.5, 0.45)}
    later = {"a": (0.2, 0.2), "b": (0.3, 0.25), "c": (0.1, 0.15)}
    result = change_tracking(reference, later)
    assert result["areas"] == 3
    assert result["change_mae"] == pytest.approx((0.05 + 0.05 + 0.1) / 3)
    assert result["direction_agreement"] == pytest.approx(2 / 3)
    assert result["change_correlation"] > 0.9
