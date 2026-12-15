import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

from sudan_radar.search import Scene

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "plan_run.py"
HEADER = "event_id,kind,source_org,source_url,state,locality,window_start,window_end,label\n"


def _load_script():
    spec = importlib.util.spec_from_file_location("plan_run", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _scene(name, day):
    return Scene(name, datetime(2026, *day, tzinfo=timezone.utc), "ASCENDING", 1, 1, None)


def test_plan_run_writes_private_plans_and_prints_counts(tmp_path, monkeypatch, capsys):
    events = tmp_path / "events.csv"
    events.write_text(
        HEADER
        + "e1,burned,Example Monitor,https://example.org/r,Example State,Example Locality,2026-06-01,2026-06-10,confirmed\n"
        + "e2,burned,Example Monitor,https://example.org/r,Example State,Example Locality,2026-06-01,2026-06-10,confirmed\n",
        encoding="utf-8",
    )
    local = tmp_path / "local"
    local.mkdir()
    square = [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]
    (local / "aois.geojson").write_text(
        json.dumps({"features": [{"properties": {"event_id": "e1"}, "geometry": {"type": "Polygon", "coordinates": [square]}}]}),
        encoding="utf-8",
    )

    module = _load_script()
    scenes = [_scene("p1", (5, 1)), _scene("p2", (5, 13)), _scene("q1", (6, 20)), _scene("q2", (7, 2))]
    monkeypatch.setattr(module, "find_scenes", lambda *args, **kwargs: scenes)

    out = local / "results" / "plans.json"
    assert module.main(["--events", str(events), "--aois", str(local / "aois.geojson"), "--out", str(out)]) == 0

    plans = json.loads(out.read_text())
    assert plans["e1"]["s1_grd"]["usable"]
    assert plans["e1"]["s1_grd"]["pre"] == ["p1", "p2"]
    printed = json.loads(capsys.readouterr().out)
    assert printed["events_without_footprint"] == 1
    assert printed["usable_stacks"]["s1_grd/rainy_season"] == "1 of 1"
    assert "e1" not in json.dumps(printed)
