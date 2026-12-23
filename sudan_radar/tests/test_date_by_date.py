import importlib.util
import math
from datetime import date
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("date_by_date", ROOT / "scripts" / "date_by_date.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _site(after_db):
    # Made-up layers: 4 by 4 pixels, the left half village, the right half ring.
    village = np.zeros((4, 4), dtype=bool)
    village[:, :2] = True
    ripple = [0.0, 0.2, -0.2, 0.1]
    return {
        "pre": [(date(2024, m, 5), np.full((4, 4), -13.0 + r)) for m, r in zip((11, 1, 2, 3), ripple)],
        "post": [(date(2024, 6 + i, 20), np.where(village, -13.0 + db + ripple[i], -13.0)) for i, db in enumerate(after_db)],
        "village": village, "ring": ~village}


def test_a_fall_then_a_rise_hides_from_the_full_stack_but_not_from_an_early_cut():
    module = _load()
    site = _site([-2.0, -2.0, 4.0])
    early, full = module.score_up_to(site, (7, 24)), module.score_up_to(site, (8, 31))
    assert early > 5 > full
    assert math.isnan(module.score_up_to(site, (6, 25)))  # one image is not a stack


def test_change_by_date_is_against_the_sites_own_dry_months():
    module = _load()
    out = module.change_by_date(_site([-2.0, 1.0]))
    village, ring = out[date(2024, 6, 20)]
    base = np.mean([0.2, -0.2, 0.1])
    assert village == pytest.approx(-2.0 - base, abs=1e-6)
    assert ring == pytest.approx(0.0 - base, abs=1e-6)
