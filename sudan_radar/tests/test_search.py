import json
import urllib.parse
from datetime import date

import pytest

from sudan_radar.search import build_url, count_scenes, find_scenes, plan_stacks

WKT = "POLYGON((0 0, 1 0, 1 1, 0 1, 0 0))"  # placeholder square in the ocean


def _feature(name, start, direction="ASCENDING", path=1):
    return {
        "type": "Feature",
        "geometry": {"type": "Polygon", "coordinates": []},
        "properties": {
            "sceneName": name,
            "startTime": start,
            "flightDirection": direction,
            "pathNumber": path,
            "frameNumber": 10,
            "url": f"https://example.org/{name}.zip",
        },
    }


def test_build_url_uses_documented_keywords():
    url = build_url("nisar_gcov", WKT, date(2026, 7, 1), date(2026, 8, 1), output="count")
    query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
    assert query["dataset"] == "NISAR"
    assert query["processingLevel"] == "GCOV"
    assert query["intersectsWith"] == WKT
    assert query["output"] == "count"


def test_build_url_rejects_bad_input():
    with pytest.raises(ValueError):
        build_url("landsat", WKT, date(2026, 1, 1), date(2026, 2, 1))
    with pytest.raises(ValueError):
        build_url("s1_grd", WKT, date(2026, 2, 1), date(2026, 1, 1))


def test_count_and_find_with_fake_transport():
    payload = {
        "type": "FeatureCollection",
        "features": [
            _feature("b", "2026-07-13T04:00:00Z"),
            _feature("a", "2026-07-01T04:00:00Z"),
        ],
    }
    assert count_scenes("s1_grd", WKT, date(2026, 7, 1), date(2026, 8, 1), transport=lambda url: b"42\n") == 42
    scenes = find_scenes("s1_grd", WKT, date(2026, 7, 1), date(2026, 8, 1), transport=lambda url: json.dumps(payload).encode())
    assert [scene.scene_id for scene in scenes] == ["a", "b"]
    assert scenes[0].track == ("ASCENDING", 1)
    # Scenes keep no footprint.
    assert not hasattr(scenes[0], "geometry")


def test_plan_stacks_splits_by_window_and_track():
    raw = [
        ("p1", "2026-05-01T00:00:00Z", 1),
        ("p2", "2026-05-13T00:00:00Z", 1),
        ("in", "2026-06-10T00:00:00Z", 1),  # inside the window: dropped
        ("q1", "2026-06-25T00:00:00Z", 1),
        ("q2", "2026-07-07T00:00:00Z", 1),
        ("late", "2026-12-01T00:00:00Z", 1),  # beyond post_days: dropped
        ("other", "2026-05-02T00:00:00Z", 2),
    ]
    payload = {"features": [_feature(name, start, path=path) for name, start, path in raw]}
    scenes = find_scenes("s1_grd", WKT, date(2026, 1, 1), date(2026, 12, 31), transport=lambda url: json.dumps(payload).encode())
    plans = plan_stacks(scenes, date(2026, 6, 1), date(2026, 6, 20))
    best = plans[0]
    assert best.usable
    assert [s.scene_id for s in best.pre] == ["p1", "p2"]
    assert [s.scene_id for s in best.post] == ["q1", "q2"]
    assert not plans[1].usable


def test_geometry_to_wkt():
    from sudan_radar.search import geometry_to_wkt

    square = [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]
    assert geometry_to_wkt({"type": "Polygon", "coordinates": [square]}) == "POLYGON((0 0, 1 0, 1 1, 0 1, 0 0))"
    assert geometry_to_wkt({"type": "MultiPolygon", "coordinates": [[square]]}).startswith("MULTIPOLYGON(((")
    with pytest.raises(ValueError):
        geometry_to_wkt({"type": "Point", "coordinates": [0, 0]})
