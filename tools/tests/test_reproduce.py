"""Tests for tools/reproduce.py on small hand-written tables (test inputs only)."""

import csv
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import reproduce  # noqa: E402

COLUMNS = {"share": {"abs": 0.03}, "passes": {"rel": 0.15}}


def rows(*items):
    return [{"iso3": i, "year": str(y), "share": str(s), "passes": str(p)} for i, y, s, p in items]


def test_small_drift_inside_tolerance_matches():
    a = rows(("AAA", 2022, 0.50, 20))
    b = rows(("AAA", 2022, 0.52, 22))
    assert reproduce.compare(a, b, ["iso3", "year"], COLUMNS, {}) == []


def test_drift_beyond_tolerance_and_missing_rows_are_differences():
    a = rows(("AAA", 2022, 0.50, 20), ("BBB", 2022, 0.1, 5))
    b = rows(("AAA", 2022, 0.60, 30), ("CCC", 2022, 0.1, 5))
    diffs = reproduce.compare(a, b, ["iso3", "year"], COLUMNS, {})
    lines = sorted(d.line() for d in diffs)
    assert "AAA 2022 share: committed 0.5, rerun 0.6" in lines
    assert "AAA 2022 passes: committed 20, rerun 30" in lines
    assert "BBB 2022: row in committed only" in lines
    assert "CCC 2022: row in rerun only" in lines


def test_where_limits_rows_to_the_checked_years_and_places():
    a = rows(("AAA", 2019, 0.0, 1), ("AAA", 2022, 0.5, 20), ("ZZZ", 2022, 0.9, 1))
    b = rows(("AAA", 2022, 0.5, 20))
    where = {"iso3": ["AAA"], "year": {"gte": 2021}}
    assert reproduce.compare(a, b, ["iso3", "year"], COLUMNS, where) == []


def test_text_cells_must_match_exactly():
    assert reproduce.within("sentinel-1a", "sentinel-1a", {})
    assert not reproduce.within("sentinel-1a", "sentinel-1c", {"abs": 1})


def test_main_counts_checks_that_differ_or_fail(tmp_path, monkeypatch):
    committed = tmp_path / "committed.csv"
    with committed.open("w", newline="") as f:
        w = csv.DictWriter(f, ["iso3", "year", "share", "passes"])
        w.writeheader()
        w.writerows(rows(("AAA", 2022, 0.5, 20)))
    manifest = tmp_path / "m.json"
    check = {"what": "test", "command": "rebuild --out {out}", "produces": "t.csv", "committed": str(committed),
             "keys": ["iso3", "year"], "columns": COLUMNS}
    manifest.write_text(json.dumps({"checks": [dict(check, id="same"), dict(check, id="moved"),
                                               dict(check, id="broken")], "not_rerun": []}))
    monkeypatch.setattr(reproduce, "ROOT", tmp_path)

    def runner(command, **_):
        out = Path(command[-1])
        name = out.name
        if name == "broken":
            return SimpleNamespace(returncode=1, stderr="archive down\n")
        with (out / "t.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, ["iso3", "year", "share", "passes"])
            w.writeheader()
            w.writerows(rows(("AAA", 2022, 0.5 if name == "same" else 0.9, 20)))
        return SimpleNamespace(returncode=0, stderr="")

    report = tmp_path / "report.md"
    assert reproduce.main(["--manifest", str(manifest), "--report", str(report), "--scratch", str(tmp_path / "s")],
                          runner=runner) == 2
    text = report.read_text()
    assert "## same: matches" in text and "## moved: differs" in text and "## broken: failed" in text


def test_shipped_manifest_lists_valid_checks():
    manifest = json.loads((Path(__file__).resolve().parents[1] / "reproduce.json").read_text())
    for check in manifest["checks"]:
        assert {"id", "what", "command", "produces", "committed", "keys", "columns"} <= set(check)
        assert (Path(__file__).resolve().parents[2] / check["committed"]).exists()
    assert manifest["not_rerun"], "say what is not rerun, and why"


def test_a_check_that_compares_nothing_fails():
    import pytest
    good = rows(("AAA", 2022, 0.5, 20))
    with pytest.raises(ValueError, match="no committed row"):
        reproduce.compare([], [], ["iso3"], COLUMNS, {})
    with pytest.raises(ValueError, match="no column gone"):
        reproduce.compare(good, good, ["iso3", "year"], {"gone": {"abs": 1}}, {})
    with pytest.raises(ValueError, match="two rows for AAA 2022"):
        reproduce.compare(good + good, good, ["iso3", "year"], COLUMNS, {})


def test_a_misspelt_check_id_is_an_error_not_a_pass():
    import pytest
    with pytest.raises(SystemExit) as stop:
        reproduce.main(["--only", "no-such-check"], runner=None)
    assert stop.value.code == 2
