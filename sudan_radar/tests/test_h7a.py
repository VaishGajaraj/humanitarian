"""H7a pairing and matching. Values here are made up for the test."""

import importlib.util
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_pairs_and_matched_half():
    h = _load("h7a_score")
    scores = {"scores": {"yhrl24-01": 1.0, "pl21-01": 0.5, "yhrl24-02": 0.2, "pl21-02": 0.9,
                         "yhrl24-03": 0.4, "pl21-03": None, "yhrl24-04": 0.7, "pl21-04": 0.1,
                         "yhrl24-05": 0.3, "pl21-05": 0.2}}
    ndvi = {}
    for i, (b, c) in enumerate([(0.10, 0.11), (0.30, 0.00), (0.1, 0.1), (0.05, 0.05), (0.2, math.nan)], 1):
        for eid, vc in ((f"yhrl24-{i:02d}", b), (f"pl21-{i:02d}", c)):
            ndvi[f"{eid}|pre"] = {"ndvi": 0.2}
            ndvi[f"{eid}|post"] = {"ndvi": 0.2 + vc}
    pairs, missing = h.build_pairs(h.flatten_scores(scores), ndvi, "yhrl24", "pl21", {"02"} - {"02"})
    assert [p["n"] for p in pairs] == ["01", "02", "04"]
    assert missing == {"no radar score": 1, "no NDVI in a window": 1, "dropped": 0}
    half = h.matched_half(pairs)
    assert [p["n"] for p in half] == ["04"]
    assert h.auc_of(half) == 1.0


def test_drop_leaves_pairs_out_and_window_dates():
    h = _load("h7a_score")
    pairs, missing = h.build_pairs({"yhrl24-01": 1.0, "pl21-01": 0.0}, {}, "yhrl24", "pl21", {"01"})
    assert pairs == [] and missing["dropped"] == 1
    n = _load("h7a_ndvi")

    class E:
        from datetime import date
        window_start, window_end = date(2024, 3, 31), date(2024, 6, 12)

    w = n.windows(E)
    assert str(w["pre"][0]) == "2023-10-03" and str(w["pre"][1]) == "2024-03-30"
    assert str(w["post"][0]) == "2024-06-13" and str(w["post"][1]) == "2024-08-11"
