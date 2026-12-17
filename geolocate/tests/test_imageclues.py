"""Calibration and pick need only numpy; made-up scores, no photos or models."""

import numpy as np
import pytest

from geolocate import ALL_KINDS, KIND_PROMPTS, Calibration


def test_every_kind_has_one_prompt():
    assert set(KIND_PROMPTS) == set(ALL_KINDS)


def test_pick_reads_each_kind_against_its_own_spread():
    kinds = ["a", "b", "c"]
    usual = np.array([[0.20, 0.30, 0.10], [0.22, 0.30, 0.12], [0.18, 0.30, 0.08], [0.20, 0.30, 0.10]])
    usual[:, 1] += [0.001, -0.001, 0.001, -0.001]
    cal = Calibration.fit(usual)
    # "b" has the highest raw score but is at its usual level; "a" and "c" stand out.
    photo = np.array([0.30, 0.30, 0.25])
    assert cal.pick(photo, z=1.5, top=3, kinds=kinds) == ["c", "a"]
    assert cal.pick(photo, z=1.5, top=1, kinds=kinds) == ["c"]
    assert cal.pick(usual[0], z=1.5, top=3, kinds=kinds) == []


def test_fit_needs_two_photos():
    with pytest.raises(ValueError):
        Calibration.fit(np.array([[0.1, 0.2]]))
