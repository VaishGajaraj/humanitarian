import numpy as np
import pytest

from planted_area.signals import combined_score, season_cv, sowing_dip


def test_season_cv_is_zero_for_a_flat_series_and_high_for_a_crop_curve():
    flat = np.full((10, 1), 0.01)
    crop = np.concatenate([np.full(4, 0.004), np.linspace(0.004, 0.04, 6)])[:, None]
    assert season_cv(flat)[0] == pytest.approx(0.0)
    assert season_cv(crop)[0] > 0.5


def test_season_cv_needs_three_valid_scenes():
    stack = np.array([[0.01, 0.01], [np.nan, 0.02], [np.nan, 0.03]])
    cv = season_cv(stack)
    assert np.isnan(cv[0]) and np.isfinite(cv[1])
    with pytest.raises(ValueError):
        season_cv(np.ones((2, 3)))


def test_sowing_dip_finds_a_transient_drop_but_not_a_steady_decline():
    transient = np.array([0.7, 0.7, 0.15, 0.6, 0.5, 0.4])
    steady = np.array([0.7, 0.6, 0.5, 0.4, 0.3, 0.2])
    dips = sowing_dip(np.stack([transient, steady], axis=1))
    assert dips[0] == pytest.approx(0.5)
    assert dips[1] == pytest.approx(0.0)


def test_sowing_dip_window_limits_where_the_dip_may_be():
    late = np.array([0.7, 0.7, 0.7, 0.7, 0.1, 0.7])
    assert sowing_dip(late, window=slice(0, 3)) == pytest.approx(0.0)
    assert sowing_dip(late, window=slice(3, 6)) == pytest.approx(0.6)
    with pytest.raises(ValueError):
        sowing_dip(np.array([0.5, 1.2, 0.5]))


def test_combined_score_averages_ranks_and_propagates_nan():
    a = np.array([1.0, 2.0, 3.0, np.nan])
    b = np.array([30.0, 20.0, 10.0, 5.0])
    combined = combined_score(a, b)
    assert np.allclose(combined[:3], [0.5, 0.5, 0.5])
    assert np.isnan(combined[3])
    assert np.allclose(combined_score(a)[:3], [0.0, 0.5, 1.0])
