import csv
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("exposure_split", ROOT / "scripts" / "exposure_split.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write(path, header, rows):
    with path.open("w", newline="") as handle:
        w = csv.writer(handle)
        w.writerow(header)
        w.writerows(rows)


def test_split_counts_each_event_under_its_group_and_skips_vague_ones(tmp_path):
    m = _load()
    local = tmp_path / "local"
    local.mkdir()
    # Test points in the open South Atlantic.
    _write(local / "events.csv", ["date_start", "latitude", "longitude", "best", "where_prec", "type_of_violence"], [
        ["2022-02-10", "-39.6", "-19.65", "7", "1", "1"],
        ["2022-03-01", "-39.6", "-19.65", "3", "1", "3"],
        ["2022-02-11", "-39.6", "-19.55", "5", "1", "3"],
        ["2022-02-12", "-39.6", "-19.55", "9", "5", "3"],   # vague: left out
        ["2023-02-12", "-39.6", "-19.55", "2", "1", "3"],   # no verdict for 2023
    ])
    _write(local / "v.csv", ["iso3", "year", "quarter", "lon", "lat", "looks", "dark"], [
        ["XXX", "2022", "1", "-19.65", "-39.6", "4", "0"],
        ["XXX", "2022", "1", "-19.55", "-39.6", "0", "1"],
    ])
    rows, note = m.split(local / "events.csv", m.read_verdicts(local / "v.csv"), "type_of_violence",
                         {"1": "state", "3": "one-sided"})
    assert rows == [
        {"iso3": "XXX", "year": 2022, "group": "one-sided", "events": 2, "events_dark": 1, "weight": 8, "weight_dark": 5},
        {"iso3": "XXX", "year": 2022, "group": "state", "events": 1, "events_dark": 0, "weight": 7, "weight_dark": 0},
    ]
    assert note == {"matched": 3, "no_verdict": 1, "vague_location": 1, "unreadable": 0}


def test_split_refuses_inputs_outside_local_and_withholds_small_groups(tmp_path):
    m = _load()
    with pytest.raises(SystemExit):
        m.main([str(tmp_path / "e.csv"), str(tmp_path / "v.csv"), "--column", "x", "--out", str(tmp_path / "o.csv")])
    local = tmp_path / "local"
    local.mkdir()
    _write(local / "e.csv", ["date_start", "latitude", "longitude", "kind"],
           [["2022-01-0%d" % d, "-39.6", "-19.65", "a"] for d in range(1, 7)] + [["2022-01-07", "-39.6", "-19.65", "b"]])
    _write(local / "v.csv", ["iso3", "year", "quarter", "lon", "lat", "looks", "dark"],
           [["XXX", "2022", "1", "-19.65", "-39.6", "0", "1"]])
    assert m.main([str(local / "e.csv"), str(local / "v.csv"), "--column", "kind", "--out", str(local / "o.csv")]) == 0
    out = list(csv.DictReader((local / "o.csv").open()))
    assert [(r["group"], r["events"], r["events_dark"]) for r in out] == [("a", "6", "6")]


def test_split_by_quarter_uses_the_event_date_when_the_file_has_no_quarter_column(tmp_path):
    m = _load()
    local = tmp_path / "local"
    local.mkdir()
    # Test points in the open South Atlantic.
    _write(local / "events.csv", ["date_start", "latitude", "longitude", "best"], [
        ["2022-02-10", "-39.6", "-19.65", "7"],
        ["2022-05-01", "-39.6", "-19.65", "3"],
    ])
    _write(local / "v.csv", ["iso3", "year", "quarter", "lon", "lat", "looks", "dark"], [
        ["XXX", "2022", "1", "-19.65", "-39.6", "0", "1"],
        ["XXX", "2022", "2", "-19.65", "-39.6", "5", "0"],
    ])
    rows, _ = m.split(local / "events.csv", m.read_verdicts(local / "v.csv"), "quarter")
    assert [(r["group"], r["events_dark"], r["weight_dark"]) for r in rows] == [("Q1", 1, 7), ("Q2", 0, 0)]


def test_split_can_keep_only_the_most_precise_events(tmp_path):
    m = _load()
    local = tmp_path / "local"
    local.mkdir()
    # Test points in the open South Atlantic.
    _write(local / "events.csv", ["date_start", "latitude", "longitude", "best", "where_prec"], [
        ["2022-02-10", "-39.6", "-19.65", "7", "1"],
        ["2022-02-11", "-39.6", "-19.65", "3", "2"],
    ])
    _write(local / "v.csv", ["iso3", "year", "quarter", "lon", "lat", "looks", "dark"],
           [["XXX", "2022", "1", "-19.65", "-39.6", "0", "1"]])
    verdicts = m.read_verdicts(local / "v.csv")
    rows, note = m.split(local / "events.csv", verdicts, "quarter", max_precision=1)
    assert [(r["events"], r["weight"]) for r in rows] == [(1, 7)]
    assert note["vague_location"] == 1
    rows, _ = m.split(local / "events.csv", verdicts, "quarter")
    assert [(r["events"], r["weight"]) for r in rows] == [(2, 10)]
