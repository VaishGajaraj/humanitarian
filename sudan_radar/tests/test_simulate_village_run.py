"""The simulated end-to-end run: files on disk, through score_run.py, both signals."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path

import pytest

pytest.importorskip("rasterio")
pytest.importorskip("h5py")

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "simulate_village_run.py"


def _load():
    spec = importlib.util.spec_from_file_location("simulate_village_run", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_simulated_run_scores_every_site_with_both_signals(tmp_path):
    workdir = tmp_path / "local" / "sim"
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        assert _load().main(["--workdir", str(workdir), "--sites-per-class", "5"]) == 0
    summaries = json.loads(printed.getvalue())

    assert set(summaries) == {
        "backscatter, background none",
        "backscatter, background ring",
        "coherence, background none",
        "coherence, background ring",
    }
    for summary in summaries.values():
        assert summary["events_scored"] == 10
        assert summary["events_failed"] == 0
        overall = summary["groups"]["all"]
        assert overall["n_burned"] == 5 and overall["n_control"] == 5
        assert overall["auc"] > 0.5  # better than a coin flip, even on a small draw
    # Per-site scores stay private, under local/.
    assert sorted(p.name for p in (workdir / "results").iterdir()) == [
        "scores_backscatter_none.json",
        "scores_backscatter_ring.json",
        "scores_coherence_none.json",
        "scores_coherence_ring.json",
    ]


def test_workdir_must_be_under_local(tmp_path):
    with pytest.raises(SystemExit):
        _load().main(["--workdir", str(tmp_path / "elsewhere")])
