"""Tests for the clear-pixel NDVI step. Arrays here are made up for the test only."""

import numpy as np

from hcommon.s2ndvi import clear_ndvi


def test_keeps_only_clear_pixels_inside_disc():
    n = 5
    red = np.full((n, n), 0.1)
    nir = np.full((n, n), 0.3)
    scl = np.full((n, n), 4.0)
    scl[2, 2] = 9.0  # cloud at the centre is dropped
    vals = clear_ndvi(red, nir, scl, radius_m=10.0)  # 10 m disc on a 10 m grid: centre and 4 neighbours
    assert len(vals) == 4
    assert np.allclose(vals, 0.5)


def test_zero_reflectance_is_skipped():
    red = np.zeros((3, 3)); nir = np.zeros((3, 3)); scl = np.full((3, 3), 5.0)
    assert clear_ndvi(red, nir, scl, radius_m=20.0).size == 0
