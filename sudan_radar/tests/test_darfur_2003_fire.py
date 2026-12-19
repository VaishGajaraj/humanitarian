"""Set selection, flags and interval for amendment 8. Rows here are made up for the test."""

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load():
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("darfur_2003_fire", ROOT / "scripts" / "darfur_2003_fire.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _row(status, lat, lon, y1="", y2="", size=""):
    return {"STATUS": status, "LAT_DD": str(lat), "LONG_DD": str(lon), "YR_RANGE1": y1,
            "YR_RANGE2": y2, "YR_CONFIRM": y1 if y1 == y2 else f"{y1}/{y2}", "APROX_STR2": size}


def test_sets_follow_amendment_8():
    d = _load()
    rows = [
        _row("DESTROYED", 3.1, 4.1, "2003", "2003", "50"),
        _row("DESTROYED", 3.2, 4.2, "2003", "2004"),
        _row("DESTROYED ", 3.3, 4.3, "2004", "2005"),   # range leaves 2003-04: out
        _row("DESTROYED", 3.3, 4.3, "", ""),            # no year: out
        _row("DAMAGED", 3.4, 4.4, "2004", "2004"),
        _row("NO DAMAGE", 3.4, 4.4),                    # same 0.5 degree cell: kept
        _row("NO DAMAGE", 7.1, 8.1),                    # cell without burned rows: dropped
        _row("NO DAMAGE", "", ""),                        # no position: dropped
    ]
    villages, dropped = d.pick_sets(rows)
    kinds = [v["set"] for v in villages]
    assert kinds.count("burned") == 2 and kinds.count("damaged") == 1 and kinds.count("comparison") == 1
    assert dropped == {"no damage outside burned cells": 1, "no position": 1}


def test_flags_split_war_and_prewar_by_satellite():
    d = _load()
    villages = [{"set": "burned"}, {"set": "burned"}, {"set": "comparison"}]
    fire_days = {
        "0": [["aqua", "2003-05-01"]],
        "1": [["terra", "2001-01-10"], ["terra", "2004-12-31"]],
        "2": [["aqua", "2001-06-01"], ["terra", "2005-01-01"]],
    }
    f = d.flags(villages, fire_days)
    assert [v["war_any"] for v in f] == [True, True, False]
    assert [v["war_terra"] for v in f] == [False, True, False]
    assert [v["prewar_terra"] for v in f] == [False, True, False]


def test_block_bootstrap_is_seeded_and_brackets_the_estimate():
    d = _load()
    groups = {str(i): [{"set": "burned", "war_any": i % 3 == 0}] * 5 for i in range(30)}

    def r(pick):
        return d.rate(pick, "war_any", "burned")

    lo, hi = d.block_bootstrap(groups, r, resamples=500)
    assert (lo, hi) == d.block_bootstrap(groups, r, resamples=500)
    assert lo < r([v for g in groups.values() for v in g]) < hi
