import importlib.util
from pathlib import Path

import pytest
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("edge_image_check", ROOT / "scripts" / "edge_image_check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_signed_distance_is_positive_inside_and_negative_outside():
    m = _load()
    # A synthetic one-degree footprint in the open South Atlantic.
    fp = box(-31.0, -41.0, -30.0, -40.0)
    inside = m.signed_km(fp, -30.5, -40.9)   # 0.1 degree of latitude from the south edge
    outside = m.signed_km(fp, -30.5, -41.1)
    assert inside == pytest.approx(11.057, rel=1e-3)
    assert outside == pytest.approx(-11.057, rel=1e-3)


def test_pass_distance_takes_the_best_scene_of_a_pass():
    m = _load()
    items = [
        {"day": "2023-01-02", "pass": ("2023-01-02", "a", 1), "geometry": box(-31, -41, -30, -40).__geo_interface__},
        {"day": "2023-01-02", "pass": ("2023-01-02", "a", 1), "geometry": box(-33, -41, -32, -40).__geo_interface__},
    ]
    d = m.pass_distances(items, -30.5, -40.5)
    assert list(d) == [("2023-01-02", "a", 1)] and d[("2023-01-02", "a", 1)] > 0


def test_draws_are_fixed_by_the_seed_and_follow_population():
    m = _load()
    places = [{"properties": {"name": "big", "pop_max": 9_000_000}},
              {"properties": {"name": "small", "pop_max": 1_000_000}},
              {"properties": {"name": "none", "pop_max": 0}}]
    a, b = m.draw(places, n=2000), m.draw(places, n=2000)
    assert [p["properties"]["name"] for p in a] == [p["properties"]["name"] for p in b]
    share_big = sum(p["properties"]["name"] == "big" for p in a) / len(a)
    assert 0.87 < share_big < 0.93
    assert all(p["properties"]["name"] != "none" for p in a)


def test_verdict_and_output_folder_rule(tmp_path):
    m = _load()
    assert m.verdict(2, 0, 3) is True and m.verdict(2, 1, 3) is False
    with pytest.raises(SystemExit):
        m.run(tmp_path / "places.geojson", tmp_path / "out", 2023)
