import importlib.util
import json
from pathlib import Path

import pytest

from sudan_radar.validate import auc_interval, roc_auc

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "window_check.py"


def _module():
    spec = importlib.util.spec_from_file_location("window_check", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _row(event_id, start, end):
    return {"event_id": event_id, "kind": "burned" if event_id.startswith("b") else "control",
            "window_start": start, "window_end": end}


BURNED = [_row("b24-01", "2024-03-31", "2024-06-12"), _row("b24-02", "2023-11-26", "2024-06-06"),
          _row("b24-03", "2024-05-26", "2024-06-06")]
CONTROLS = [_row("c21-01", "2021-03-31", "2021-06-12"), _row("c21-02", "2021-03-31", "2021-06-12"),
            _row("c21-03", "2021-03-31", "2021-06-12")]


def test_mismatched_finds_rows_whose_windows_differ():
    module = _module()
    assert sorted(module.mismatched(BURNED, CONTROLS)) == ["02", "03"]


def test_matched_controls_move_the_burned_window_back_whole_years():
    module = _module()
    rows = {r["event_id"]: r for r in module.matched_controls(BURNED, CONTROLS)}
    # A window that starts the year before keeps that year gap.
    assert (rows["c21-02"]["window_start"], rows["c21-02"]["window_end"]) == ("2020-11-26", "2021-06-06")
    assert (rows["c21-03"]["window_start"], rows["c21-03"]["window_end"]) == ("2021-05-26", "2021-06-06")
    assert rows["c21-01"] == CONTROLS[0]
    assert module.mismatched(BURNED, list(rows.values())) == {}


def test_leap_day_falls_back_to_the_28th():
    assert _module()._move_back("2024-02-29", 3) == "2021-02-28"


def test_auc_variants_drop_both_halves_of_a_pair():
    module = _module()
    scores = {"b24-01": 1.0, "b24-02": 3.0, "c21-01": 2.0, "c21-02": 0.0}
    out = module.auc_variants(scores, "b24", "c21", {"02"}, matched={"b24-01": 1.0, "c21-01": 0.5})
    assert out["as_scored"]["auc"] == 0.75
    assert out["without_mismatched"]["auc"] == 0.0
    assert out["matched_windows"]["auc"] == 1.0
    assert out["mismatched_scored"] == 1


def test_auc_interval_brackets_the_estimate_and_is_reproducible():
    positive, negative = [0.1, 0.4, 0.5, 0.9, 1.2], [0.2, 0.3, 0.6, 0.7, 0.8]
    low, high = auc_interval(positive, negative, resamples=500, seed=7)
    assert low <= roc_auc(positive, negative) <= high
    assert (low, high) == auc_interval(positive, negative, resamples=500, seed=7)


def test_matched_mode_refuses_a_path_outside_local(tmp_path):
    module = _module()
    burned, controls = tmp_path / "b.csv", tmp_path / "c.csv"
    for path, rows in ((burned, BURNED), (controls, CONTROLS)):
        path.write_text("event_id,kind,window_start,window_end\n" + "".join(
            f"{r['event_id']},{r['kind']},{r['window_start']},{r['window_end']}\n" for r in rows))
    with pytest.raises(SystemExit):
        module.main(["matched", "--burned", str(burned), "--controls", str(controls), "--out", str(tmp_path / "x.csv")])
    out = tmp_path / "local" / "x.csv"
    assert module.main(["matched", "--burned", str(burned), "--controls", str(controls), "--out", str(out)]) == 0
    assert "2020-11-26" in out.read_text()
