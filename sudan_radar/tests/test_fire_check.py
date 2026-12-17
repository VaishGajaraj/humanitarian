import importlib.util
import math
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("fire_check", ROOT / "scripts" / "fire_check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_look_classes_follow_the_product_legend():
    fc = _load()
    assert fc.look([0, 0, 0, 0, 3, 0, 0, 0, 0, 0]) == "cloudy"
    assert fc.look([0, 0, 0, 0, 3, 1, 0, 0, 0, 0]) == "clear"
    assert fc.look([0, 0, 0, 0, 3, 0, 0, 1, 0, 0]) == "fire"
    assert fc.look([2, 1, 0, 0, 0, 0, 0, 0, 0, 0]) == "unusable"
    assert fc.look([0] * 10) == "unusable"


def test_fisher_one_sided_matches_hand_computed_tail():
    fc = _load()
    # Table [[3, 1], [1, 3]]: P(X >= 3) = (C(4,3)C(4,1) + C(4,4)C(4,0)) / C(8,4) = 17/70.
    assert fc.fisher_one_sided(3, 1, 1, 3) == pytest.approx(17 / 70)
    assert fc.fisher_one_sided(0, 4, 4, 0) == pytest.approx(1.0)


def test_discs_shift_by_the_stated_distance_and_add_a_year_later():
    fc = _load()
    # A synthetic site in the open South Atlantic.
    site = {"id": "x", "group": "g", "lon": -30.0, "lat": -40.0,
            "start": date(2024, 3, 31), "end": date(2024, 6, 12)}
    out = fc.discs([site], shift_km=5.0)
    kinds = [d["kind"] for d in out]
    assert kinds == ["site", "shift_n", "shift_s", "shift_e", "shift_w", "placebo"]
    for d in out[1:5]:
        dx = (d["lon"] - site["lon"]) * 111.32 * math.cos(math.radians(site["lat"]))
        dy = (d["lat"] - site["lat"]) * 110.57
        assert math.hypot(dx, dy) == pytest.approx(5.0, rel=1e-6)
    assert out[5]["start"] == date(2025, 3, 31) and out[5]["end"] == date(2025, 6, 12)
    assert [d["n"] for d in out] == list(range(6))


def test_out_folder_must_be_git_ignored(tmp_path):
    fc = _load()
    with pytest.raises(SystemExit):
        fc.main(["summary", "--out", str(tmp_path / "results")])


def test_cross_with_source_counts_only_shared_sites():
    fc = _load()
    flagged = {"a": True, "b": False, "c": False, "d": True}
    source = {"a": True, "b": True, "c": False, "e": True}
    cells = fc.cross_with_source(flagged, source)
    assert cells == {(True, True): 1, (True, False): 1, (False, True): 0, (False, False): 1}
