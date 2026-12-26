"""The scripts that check the published counts a second way. Every number here is made up for the test."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def script(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_forecast_tally_counts_both_kinds_of_miss():
    got = script("forecast_test").tally(forecast=[0, 0, 2, 1], planned=[0, 0, 1, 1], seen=[1, 0, 1, 0])
    assert (got["forecast_no_pass"], got["of_those_already_seen"]) == (2, 1)
    assert (got["planned_by_test_day"], got["of_those_not_seen"]) == (2, 1)


def test_who_covered_splits_dark_land_and_weighs_it_by_size():
    g = {"y": np.array([0, 0, 0, 60, 0]), "iso": np.array(["AAA", "AAA", "AAA", "AAA", ""])}
    before = {"all": np.array([6, 6, 1, 6, 6]), "a": np.array([0, 5, 1, 0, 0])}
    after = {"all": np.array([0, 2, 0, 0, 0])}
    world = script("world_recount").who(before, after, g, squares=1)[0]
    # dark: three squares at the equator (size 1 each) and one at 60 degrees (size 0.5); the sea square is left out
    assert world["squares"] == 4 and world["dark_2023"] == 1
    assert world["dark_that_needed_1b"] == round(1.5 / 3.5, 4)
    assert world["dark_that_1a_had_covered"] == world["dark_already_in_2021"] == round(1 / 3.5, 4)


LOG = """2026-01-02T00:00:00.1Z === city check ===
2026-01-02T00:00:01.1Z Testville,TST,2025,asf-all,2025-01-09,sentinel-1c,31
2026-01-02T00:00:01.1Z Testville,TST,2025,asf-all,2025-12-09,sentinel-1c,31
2026-01-02T00:00:01.1Z Testville,TST,2025,asf-all,total,{total},
2026-01-02T00:00:02.1Z === end ===
"""


def test_log_rows_are_split_by_quarter_and_must_match_the_printed_total():
    rows_of = script("second_archive_places").rows_of
    row = rows_of(LOG.format(total=2), "1")[0]
    assert [row[k] for k in ("q1", "q2", "q3", "q4", "passes", "read")] == [1, 0, 0, 1, 2, "2026-01-02"]
    with pytest.raises(SystemExit):
        rows_of(LOG.format(total=3), "1")
