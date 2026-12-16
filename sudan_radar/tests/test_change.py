import numpy as np
import pytest

from sudan_radar.change import amplitude_change, coherence_drop, footprint_score, welch_t

RNG = np.random.default_rng(7)
SHAPE = (20, 20)


def _village_mask():
    mask = np.zeros(SHAPE, dtype=bool)
    mask[6:12, 6:12] = True
    return mask


def test_amplitude_change_is_high_inside_burned_footprint():
    mask = _village_mask()
    pre = RNG.gamma(shape=8.0, scale=0.02, size=(12, *SHAPE))
    post = RNG.gamma(shape=8.0, scale=0.02, size=(5, *SHAPE))
    post[:, mask] *= 0.3  # roofs gone: backscatter falls by about 5 dB

    change = amplitude_change(pre, post)
    inside = footprint_score(change, mask)
    outside = footprint_score(change, ~mask)
    assert inside > 3 * outside


def test_coherence_drop_flags_disturbed_arid_ground():
    mask = _village_mask()
    pre = np.clip(RNG.normal(0.8, 0.04, size=(6, *SHAPE)), 0, 1)
    post = np.clip(RNG.normal(0.8, 0.04, size=(3, *SHAPE)), 0, 1)
    post[:, mask] = np.clip(RNG.normal(0.25, 0.05, size=(3, int(mask.sum()))), 0, 1)

    drop = coherence_drop(pre, post)
    assert footprint_score(drop, mask) > 0.5
    assert abs(footprint_score(drop, ~mask)) < 0.15


def test_coherence_drop_is_nan_where_ground_was_never_stable():
    pre = np.full((4, *SHAPE), 0.8)
    pre[:, :5, :5] = 0.1  # vegetation or water: never coherent
    post = np.full((3, *SHAPE), 0.8)
    drop = coherence_drop(pre, post)
    assert np.isnan(drop[:5, :5]).all()
    assert np.isfinite(drop[10:, 10:]).all()


def test_inputs_are_validated():
    with pytest.raises(ValueError):
        welch_t(np.zeros((1, 3, 3)), np.zeros((3, 3, 3)))
    with pytest.raises(ValueError):
        welch_t(np.zeros((3, 3, 3)), np.zeros((3, 4, 4)))
    with pytest.raises(ValueError):
        coherence_drop(np.full((3, 2, 2), 1.5), np.full((3, 2, 2), 0.5))


def test_footprint_score_handles_empty_or_nodata_masks():
    change = np.full(SHAPE, np.nan)
    assert np.isnan(footprint_score(change, _village_mask()))


def test_background_correction_removes_change_shared_with_the_surroundings():
    from sudan_radar.change import background_corrected_score

    change_map = np.full((20, 20), 2.0)  # the whole scene changed, as after rain
    mask = np.zeros((20, 20), dtype=bool)
    mask[8:12, 8:12] = True
    ring = np.zeros_like(mask)
    ring[2:18, 2:18] = True
    ring[6:14, 6:14] = False
    assert background_corrected_score(change_map, mask, ring) == pytest.approx(0.0)

    change_map[mask] = 5.0  # extra change only inside the village
    assert background_corrected_score(change_map, mask, ring) == pytest.approx(3.0)


def test_background_correction_needs_enough_ring_pixels():
    from sudan_radar.change import background_corrected_score

    change_map = np.ones((10, 10))
    mask = np.zeros((10, 10), dtype=bool)
    mask[4:6, 4:6] = True
    ring = np.zeros_like(mask)
    ring[0, :5] = True
    assert np.isnan(background_corrected_score(change_map, mask, ring))
    with pytest.raises(ValueError):
        background_corrected_score(change_map, mask, ring[:5])
