import numpy as np
import pytest

from sudan_radar.coherence import _box_sum, coherence_from_slc


def _speckle(rng, shape):
    return rng.normal(size=shape) + 1j * rng.normal(size=shape)


def test_box_sum_matches_a_direct_sum():
    values = np.arange(20.0).reshape(4, 5)
    padded = np.pad(values, 1)
    expected = np.array([[padded[i : i + 3, j : j + 3].sum() for j in range(5)] for i in range(4)])
    assert np.allclose(_box_sum(values, 3), expected)


def test_identical_and_phase_shifted_images_are_fully_coherent():
    rng = np.random.default_rng(0)
    image = _speckle(rng, (60, 60))
    for other in (image, image * np.exp(0.7j)):
        gamma = coherence_from_slc(image, other)
        assert np.isfinite(gamma[2:-2, 2:-2]).all()  # only window corners at the edge lack data
        assert np.allclose(gamma[np.isfinite(gamma)], 1.0, atol=1e-5)


def test_independent_images_are_incoherent_and_mixtures_recover_gamma():
    rng = np.random.default_rng(1)
    image, noise = _speckle(rng, (200, 200)), _speckle(rng, (200, 200))
    assert np.nanmean(coherence_from_slc(image, noise)) < 0.25
    mixed = 0.6 * image + 0.8 * noise  # true coherence 0.6
    assert abs(np.nanmean(coherence_from_slc(image, mixed, window=15)) - 0.6) < 0.03


def test_no_data_is_handled_and_inputs_are_checked():
    rng = np.random.default_rng(2)
    image = _speckle(rng, (30, 30))
    holed = image.copy()
    holed[:10, :10] = np.nan
    gamma = coherence_from_slc(image, holed)
    assert np.isnan(gamma[2, 2]) and np.isfinite(gamma[20, 20])
    with pytest.raises(ValueError):
        coherence_from_slc(image, image[:10])
    with pytest.raises(ValueError):
        coherence_from_slc(image, image, window=4)
