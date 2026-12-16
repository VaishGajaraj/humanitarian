import importlib.util
from pathlib import Path

import numpy as np
import pytest

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "fixtures"))

from fake_seasons import FIELD_SHARE, simulate_area  # noqa: E402

SCRIPT = Path(__file__).resolve().parent / "fixtures" / "fake_season_run.py"


def test_simulated_area_has_the_requested_mix():
    season = simulate_area(np.random.default_rng(1), planted_share=0.3, pixels=1000)
    assert season.vh.shape == (15, 1000)
    assert season.coherence.shape == (14, 1000)
    assert season.planted.mean() == pytest.approx(0.3)
    assert np.isin(season.land, ["planted_ploughed", "planted_hand", "fallow"]).mean() == pytest.approx(FIELD_SHARE)
    assert ((season.coherence >= 0) & (season.coherence <= 1)).all()
    with pytest.raises(ValueError):
        simulate_area(np.random.default_rng(1), planted_share=0.9)


def test_simulated_seasons_script_runs_small():
    spec = importlib.util.spec_from_file_location("simulate_seasons", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    results = module.run(areas=4, pixels=400, hand_sown_share=0.5, seed=3)
    assert set(results) == {"cv (NISAR cropland algorithm)", "sowing dip", "both"}
    for metrics in results.values():
        assert 0.5 < metrics["auc_reference"] <= 1.0
        assert metrics["areas"] == 4
