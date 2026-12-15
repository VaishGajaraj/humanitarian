"""Fails if a code default drifts from what docs/preregistration.md fixed."""

import importlib.util
import inspect
from pathlib import Path

from sudan_radar import change, coherence, loaders

ROOT = Path(__file__).resolve().parents[1]


def _default(function, name):
    return inspect.signature(function).parameters[name].default


def test_defaults_match_the_preregistration():
    assert change.MIN_STABLE_COHERENCE == 0.4
    assert _default(change.footprint_score, "percentile") == 75.0
    assert _default(loaders.grid_for, "pixel_size") == 10.0
    assert _default(loaders.grid_for, "buffer_m") == 500.0
    assert _default(coherence.coherence_from_slc, "window") == 5
    assert _default(loaders.read_nisar_gslc_pair, "window") == 5

    spec = importlib.util.spec_from_file_location("plan_run", ROOT / "scripts" / "plan_run.py")
    plan_run = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(plan_run)
    assert plan_run.PRE_DAYS == 180


def test_preregistration_states_the_thresholds():
    text = (ROOT / "docs" / "preregistration.md").read_text(encoding="utf-8")
    assert "| Backscatter threshold | 3.0 |" in text
    assert "| Coherence threshold | 0.30 |" in text
    assert "17 June 2026" in text
