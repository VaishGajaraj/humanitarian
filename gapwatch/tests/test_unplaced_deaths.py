"""Deaths left out for want of a place are counted, not only events (made-up rows)."""

import csv
import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "unplaced_deaths.py"
spec = importlib.util.spec_from_file_location("unplaced_deaths", SCRIPT)
unplaced = importlib.util.module_from_spec(spec)
spec.loader.exec_module(unplaced)

ROWS = "date_start,where_prec,best\n2021-01-02 00:00:00.000,1,3\n2021-05-01,3,7\n2021-06-01,4,90\n2022-01-01,6,5\n2020-01-01,6,999\n"


def test_one_vague_event_can_hold_most_of_the_deaths(tmp_path):
    source = tmp_path / "local" / "events.csv"
    source.parent.mkdir()
    source.write_text(ROWS)
    out = tmp_path / "out" / "unplaced.csv"
    assert unplaced.main([str(source), "--from-year", "2021", "--to-year", "2022", "--out", str(out)]) == 0
    first, second = csv.DictReader(out.open())
    assert (first["events_placed"], first["deaths_placed"]) == ("2", "10")
    assert (first["events_unplaced"], first["deaths_unplaced"], first["share_deaths_unplaced"]) == ("1", "90", "0.9")
    assert second["share_deaths_unplaced"] == "1.0"


def test_the_events_file_must_be_under_local(tmp_path):
    source = tmp_path / "events.csv"
    source.write_text(ROWS)
    with pytest.raises(SystemExit):
        unplaced.main([str(source), "--from-year", "2021", "--to-year", "2022", "--out", str(tmp_path / "o.csv")])
