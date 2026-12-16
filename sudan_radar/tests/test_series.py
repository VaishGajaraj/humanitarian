import importlib.util
import json
import math
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pytest

from sudan_radar.pc_rtc import RtcScene
from sudan_radar.series import end_minus_start, local_contrast_db, max_split_t, select_series, welch_t_1d

ROOT = Path(__file__).resolve().parents[1]
HEADER = "event_id,kind,source_org,source_url,state,locality,window_start,window_end,label\n"
SQUARE = {"type": "Polygon", "coordinates": [[[-30.0, -40.0], [-29.999, -40.0], [-29.999, -39.999], [-30.0, -39.999], [-30.0, -40.0]]]}


def _load(name):
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_local_contrast_is_footprint_minus_ring_in_db():
    layer = np.full((10, 10), 0.01)
    footprint = np.zeros((10, 10), bool)
    footprint[4:7, 4:7] = True
    ring = np.zeros((10, 10), bool)
    ring[0:3, :] = True
    layer[footprint] = 0.1  # 10 dB brighter
    assert local_contrast_db(layer, footprint, ring) == pytest.approx(10.0)
    layer[ring] = np.nan  # too few valid ring pixels
    assert math.isnan(local_contrast_db(layer, footprint, ring))


def test_select_series_keeps_fixed_number_before_and_all_in_range():
    dates = [date(2024, m, 1) for m in (6, 1, 2, 3, 4, 5)] + [date(2023, 12, 1)]
    chosen = select_series(dates, date(2024, 3, 31), date(2024, 5, 31), before=2)
    assert [dates[i] for i in chosen] == [date(2024, 2, 1), date(2024, 3, 1), date(2024, 4, 1), date(2024, 5, 1)]


def test_max_split_t_finds_the_step_and_respects_the_window():
    dates = [date(2024, 1, d) for d in range(1, 9)]
    values = [0.0, 0.1, -0.1, 0.05, -3.0, -3.1, -2.9, -3.05]
    found = max_split_t(dates, values, date(2024, 1, 3))
    assert found == pytest.approx(abs(welch_t_1d(values[:4], values[4:])))
    assert found > 30
    # A window that starts after the step cannot use the cut at the step.
    assert max_split_t(dates, values, date(2024, 1, 6)) < found
    assert math.isnan(max_split_t(dates[:3], values[:3], date(2024, 1, 1)))


def test_end_minus_start_is_signed():
    assert end_minus_start([0.0, 0.0, 1.0, -2.0, -2.0], before=2) == pytest.approx(-2.0)
    assert math.isnan(end_minus_start([float("nan")] * 4, before=2))


def _table(tmp_path, rows):
    events = tmp_path / "table.csv"
    events.write_text(HEADER + "".join(rows), encoding="utf-8")
    local = tmp_path / "local"
    local.mkdir(exist_ok=True)
    aois = local / "aois.geojson"
    ids = [row.split(",", 1)[0] for row in rows]
    aois.write_text(json.dumps({"features": [{"properties": {"event_id": i}, "geometry": SQUARE} for i in ids]}), encoding="utf-8")
    return events, aois, local


def test_fetch_series_picks_dates_and_writes_manifest(tmp_path, capsys):
    module = _load("fetch_series")
    events, aois, local = _table(tmp_path, [
        "b1,burned,Example Monitor,https://example.org/r,Example State,Example Locality,2024-03-31,2024-06-12,confirmed\n",
    ])
    days = [(1, 5), (1, 17), (1, 29), (2, 10), (2, 22), (3, 5), (3, 5), (4, 10), (4, 22), (5, 4), (6, 9)]

    def fake_search(box, start, end):
        scenes = [
            RtcScene(f"S1A_{m:02d}{d:02d}_{i}", datetime(2024, m, d, 4, tzinfo=timezone.utc), "DESCENDING", 138, None, None,
                     (("vv", f"https://example.org/{i}.tif"),))
            for i, (m, d) in enumerate(days)
        ]
        scenes.append(RtcScene("other", datetime(2024, 4, 1, tzinfo=timezone.utc), "ASCENDING", 50, None, None, ()))
        return [s for s in scenes if start <= s.acquired.date() <= end]

    written = []
    code = module.main(
        ["--events", str(events), "--aois", str(aois), "--relative-orbit", "138",
         "--scenes", str(local / "scenes"), "--manifest", str(local / "m.json")],
        search=fake_search, token=lambda: "tok", read=lambda href, grid: np.ones(grid.shape),
        write=lambda path, layer, grid: (written.append(path), path.write_bytes(b"x")),
    )
    assert code == 0
    entry = json.loads((local / "m.json").read_text())["b1"]
    # Last four before 31 March (the doubled 5 March counts once), then April and May; June is cut.
    assert entry["dates"] == ["2024-01-29", "2024-02-10", "2024-02-22", "2024-03-05", "2024-04-10", "2024-04-22", "2024-05-04"]
    assert entry["n_before"] == 4 and len(written) == 7
    printed = json.loads(capsys.readouterr().out)
    assert printed["usable_sites"] == {"burned": "1 of 1"}


def test_score_series_writes_private_scores_and_prints_aggregates(tmp_path, capsys):
    module = _load("score_series")
    rows = [f"b{i},burned,Example Monitor,https://example.org/r,Example State,Example Locality,2024-03-31,2024-04-30,confirmed\n" for i in range(5)]
    rows += [f"c{i},control,Example Monitor,https://example.org/r,Example State,Example Locality,2021-03-31,2021-04-30,likely\n" for i in range(5)]
    events, aois, local = _table(tmp_path, rows)
    dates = ["2024-02-01", "2024-02-13", "2024-02-25", "2024-03-08", "2024-04-01", "2024-04-13", "2024-04-25"]
    manifest = {}
    for i in range(5):
        manifest[f"b{i}"] = {"dates": dates, "files": [f"b{i}|{k}" for k in range(7)], "n_before": 4}
        manifest[f"c{i}"] = {"dates": [d.replace("2024", "2021") for d in dates], "files": [f"c{i}|{k}" for k in range(7)], "n_before": 4}
    (local / "m.json").write_text(json.dumps(manifest), encoding="utf-8")
    rng = np.random.default_rng(0)

    def fake_read(path, grid):
        site, k = str(path).split("|")
        layer = np.full(grid.shape, 0.05) * (1 + 0.05 * rng.standard_normal(grid.shape))
        if site.startswith("b") and int(k) >= 4:
            layer *= 0.3  # the whole tile darkens; the ring darkens with it, so the burned step must come from the footprint
            from sudan_radar.loaders import footprint_mask
            layer[footprint_mask(SQUARE, grid)] *= 0.3
        return layer

    out = local / "results" / "s.json"
    assert module.main(["--events", str(events), "--aois", str(aois), "--manifest", str(local / "m.json"), "--out", str(out)], read=fake_read) == 0
    printed = json.loads(capsys.readouterr().out)
    assert printed["step"]["groups"]["dry_season"]["auc"] == 1.0
    assert printed["shift"]["groups"]["dry_season"]["auc"] == 0.0  # burned got darker against the ring
    private = json.loads(out.read_text())
    assert set(private["scores"]) == {f"b{i}" for i in range(5)} | {f"c{i}" for i in range(5)}
    with pytest.raises(SystemExit):
        module.main(["--events", str(events), "--aois", str(aois), "--manifest", str(local / "m.json"), "--out", str(tmp_path / "s.json")], read=fake_read)
