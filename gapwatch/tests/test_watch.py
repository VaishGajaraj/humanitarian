"""watch.transitions lists places that crossed the dark line or moved a lot (hand-written rows)."""

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("watch", Path(__file__).resolve().parents[1] / "scripts" / "watch.py")
watch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(watch)


def row(code, year, q, share):
    return {"iso3": code, "name": code.title(), "year": str(year), "quarter": str(q), "share_below_minimum": str(share)}


def test_crossings_and_big_moves_are_listed_and_quiet_places_are_not():
    rows = [row("AAA", 2026, 1, 0.1), row("AAA", 2026, 2, 0.4),   # went dark
            row("BBB", 2026, 1, 0.9), row("BBB", 2026, 2, 0.05),  # came back
            row("CCC", 2026, 1, 0.3), row("CCC", 2026, 2, 0.6),   # darker, already dark
            row("DDD", 2026, 1, 0.0), row("DDD", 2026, 2, 0.02),  # quiet
            row("EEE", 2026, 2, 0.9)]                              # one quarter only
    got = {a["code"]: a["change"] for a in watch.transitions(rows)}
    assert got == {"AAA": "went dark", "BBB": "came back", "CCC": "darker"}


def test_quarters_are_ordered_by_year_then_quarter():
    rows = [row("AAA", 2026, 1, 0.5), row("AAA", 2025, 4, 0.0)]
    [a] = watch.transitions(rows)
    assert a["from_quarter"] == "2025 Q4" and a["to_quarter"] == "2026 Q1" and a["change"] == "went dark"


def test_write_says_when_nothing_changed(tmp_path):
    md = watch.write([], tmp_path, "note")
    assert "No watched place" in md.read_text()


def test_a_place_whose_search_failed_is_named_not_hidden(tmp_path):
    import json
    (tmp_path / "provenance.json").write_text(json.dumps({"meta": {"search_failed": ["TWN"], "skipped_no_outline": ["XXX"]}}))
    missing = watch.left_out(tmp_path)
    assert missing == ["TWN", "XXX"]
    text = watch.write([], tmp_path, "note", missing).read_text()
    assert "Not checked this time" in text and "TWN" in text
