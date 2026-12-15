"""End-to-end test of score_run.py on synthetic rasters. Footprints are made-up squares in open ocean."""

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

rasterio = pytest.importorskip("rasterio")

from sudan_radar.loaders import grid_for  # noqa: E402

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "score_run.py"
HEADER = "event_id,kind,source_org,source_url,state,locality,window_start,window_end,label\n"


def _load_script():
    spec = importlib.util.spec_from_file_location("score_run", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _square(lon, lat, half=0.001):
    ring = [[lon - half, lat - half], [lon + half, lat - half], [lon + half, lat + half], [lon - half, lat + half]]
    return {"type": "Polygon", "coordinates": [ring + [ring[0]]]}


def _write(path, grid, data):
    from affine import Affine

    with rasterio.open(
        path, "w", driver="GTiff", height=grid.shape[0], width=grid.shape[1], count=1, dtype="float32",
        crs=grid.crs, transform=Affine(*grid.transform), nodata=float("nan"),
    ) as dst:
        dst.write(data.astype("float32"), 1)


def _setup(tmp_path, n_per_class=6):
    rng = np.random.default_rng(7)
    local = tmp_path / "local"
    scenes = local / "scenes"
    scenes.mkdir(parents=True)
    rows, features, manifest = [], [], {}
    for index in range(2 * n_per_class):
        burned = index % 2 == 0
        event_id = f"e{index:02d}"
        kind = "burned" if burned else "control"
        rows.append(
            f"{event_id},{kind},Example Monitor,https://example.org/r,Example State,Example Locality,"
            "2026-01-05,2026-01-20,confirmed\n"
        )
        geometry = _square(-33.0 + 0.01 * index, -1.0)
        features.append({"properties": {"event_id": event_id}, "geometry": geometry})
        grid = grid_for(geometry, pixel_size=10.0)
        entry = {"pre": [], "post": []}
        for phase, count in (("pre", 4), ("post", 3)):
            for scene in range(count):
                data = rng.gamma(8.0, 0.02, size=grid.shape)
                if burned and phase == "post":
                    data *= 0.3
                path = scenes / f"{event_id}_{phase}{scene}.tif"
                _write(path, grid, data)
                entry[phase].append(str(path))
        manifest[event_id] = entry

    events = tmp_path / "events.csv"
    events.write_text(HEADER + "".join(rows), encoding="utf-8")
    (local / "aois.geojson").write_text(json.dumps({"features": features}), encoding="utf-8")
    return events, local, manifest


def test_score_run_scores_privately_and_prints_aggregates(tmp_path, capsys):
    events, local, manifest = _setup(tmp_path)
    manifest["e01"]["post"][0] = str(local / "scenes" / "missing.tif")
    (local / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    out = local / "results" / "scores.json"

    module = _load_script()
    code = module.main([
        "--events", str(events), "--aois", str(local / "aois.geojson"),
        "--manifest", str(local / "manifest.json"), "--signal", "backscatter", "--reader", "geotiff",
        "--sensor", "synthetic", "--threshold", "3.0", "--out", str(out),
    ])
    assert code == 0

    private = json.loads(out.read_text())
    assert set(private["problems"]) == {"e01"}
    assert len(private["scores"]) == 11

    summary = json.loads(capsys.readouterr().out)
    assert summary["events_scored"] == 11 and summary["events_failed"] == 1
    assert summary["groups"]["all"]["auc"] == 1.0
    assert summary["groups"]["all"]["detection_rate"] == 1.0
    assert "withheld" in summary["groups"]["rainy_season"]
    assert "e00" not in json.dumps(summary)


def test_score_run_refuses_output_outside_local(tmp_path):
    events, local, manifest = _setup(tmp_path, n_per_class=1)
    (local / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    module = _load_script()
    with pytest.raises(SystemExit):
        module.main([
            "--events", str(events), "--aois", str(local / "aois.geojson"),
            "--manifest", str(local / "manifest.json"), "--signal", "backscatter", "--reader", "geotiff",
            "--sensor", "synthetic", "--threshold", "3.0", "--out", str(tmp_path / "scores.json"),
        ])


def _write_gslc(path, grid, data, pixel=5.0):
    h5py = pytest.importorskip("h5py")
    a, _, left, _, e, top = grid.transform
    x = left - 200.0 + pixel / 2 + pixel * np.arange(data.shape[1])
    y = top + 200.0 - pixel / 2 - pixel * np.arange(data.shape[0])
    with h5py.File(path, "w") as handle:
        freq = handle.create_group("science/LSAR/GSLC/grids/frequencyA")
        freq["HH"] = data.astype("complex64")
        freq["xCoordinates"] = x
        freq["yCoordinates"] = y
        freq["projection"] = np.int32(0)
        freq["projection"].attrs["epsg_code"] = int(grid.crs.split(":")[1])


def test_score_run_coherence_from_gslc_pairs(tmp_path, capsys):
    rng = np.random.default_rng(11)
    local = tmp_path / "local"
    scenes = local / "scenes"
    scenes.mkdir(parents=True)
    rows, features, manifest = [], [], {}
    for index in range(10):
        burned = index % 2 == 0
        event_id = f"g{index:02d}"
        rows.append(
            f"{event_id},{'burned' if burned else 'control'},Example Monitor,https://example.org/r,"
            "Example State,Example Locality,2026-07-05,2026-07-20,confirmed\n"
        )
        geometry = _square(-33.0 + 0.01 * index, -1.0)
        features.append({"properties": {"event_id": event_id}, "geometry": geometry})
        grid = grid_for(geometry, pixel_size=10.0)
        shape = (int(grid.shape[0] * 2 + 80), int(grid.shape[1] * 2 + 80))

        def speckle():
            return rng.normal(size=shape) + 1j * rng.normal(size=shape)

        ground = speckle()
        granules = []
        for step in range(5):
            data = speckle() if (burned and step >= 3) else ground + 0.1 * speckle()
            path = scenes / f"{event_id}_{step}.h5"
            _write_gslc(path, grid, data)
            granules.append(str(path))
        g = granules
        manifest[event_id] = {"pre": [[g[0], g[1]], [g[1], g[2]]], "post": [[g[2], g[3]], [g[3], g[4]]]}

    events = tmp_path / "events.csv"
    events.write_text(HEADER + "".join(rows), encoding="utf-8")
    (local / "aois.geojson").write_text(json.dumps({"features": features}), encoding="utf-8")
    (local / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    module = _load_script()
    code = module.main([
        "--events", str(events), "--aois", str(local / "aois.geojson"),
        "--manifest", str(local / "manifest.json"), "--signal", "coherence", "--reader", "nisar_gslc_pair",
        "--sensor", "synthetic L-band", "--threshold", "0.5", "--out", str(local / "results" / "coh.json"),
    ])
    assert code == 0
    summary = json.loads(capsys.readouterr().out)
    assert summary["events_scored"] == 10
    assert summary["groups"]["rainy_season"]["auc"] == 1.0
    assert summary["groups"]["rainy_season"]["detection_rate"] == 1.0
    assert summary["groups"]["rainy_season"]["false_alarm_rate"] == 0.0
