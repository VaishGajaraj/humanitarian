import json
from datetime import date

import pytest

from gapwatch import assess, coverage, report
from gapwatch.cli import main
from gapwatch.watchlist import load_watchlist

from conftest import FakeCatalogue

AAA = (-20, -40, -19, -39)
BBB = (-10, -40, -9, -39)
HALF_AAA = (-20, -40, -19.5, -39)  # covers the west half only


def watchlist(tmp_path):
    path = tmp_path / "watch.csv"
    path.write_text("# test\niso3,name,stake,stake_label,stake_source\n"
                    "AAA,Alpha,9.5,Very High,test\nBBB,Bravo,6.0,High,test\n", encoding="utf-8")
    return path


def months(year, bounds, n=3, day=10):
    return [(f"{year}-{m:02d}-{day:02d}", bounds) for m in (1, 2, 3)[:n]]


def table():
    t = {}
    for year in (2024, 2025):  # baselines: both areas well covered by radar and optical
        t[("sentinel-1-grd", year)] = months(year, AAA) + months(year, BBB)
        t[("sentinel-2-l2a", year)] = months(year, AAA) + months(year, BBB)
    # This year: Alpha loses all radar and keeps optical only over its west half.
    t[("sentinel-1-grd", 2026)] = months(2026, BBB)
    t[("sentinel-2-l2a", 2026)] = months(2026, HALF_AAA) + months(2026, BBB)
    return t


def run(tmp_path, catalogue, end="2026-03-31", extra=()):
    local = tmp_path / "local"
    code = main(["run", "--watchlist", str(watchlist(tmp_path)), "--end", end, "--days", "90",
                 "--cell", "0.25", "--local", str(local), "--out", str(local / "reports"), *extra],
                transport=catalogue, fetch_boundaries=lambda url: json.dumps(__import__("conftest").ATLANTIC).encode())
    assert code == 0
    return json.loads((local / "reports" / f"gapwatch_{end}.json").read_text())


def test_flags_and_ranks_the_area_that_went_dark(tmp_path):
    out = run(tmp_path, FakeCatalogue(table()))
    alpha, bravo = out["areas"]
    assert alpha["iso3"] == "AAA" and bravo["iso3"] == "BBB"
    codes = {f["code"] for f in alpha["flags"]}
    assert {"RADAR_DARK", "RADAR_DROP", "OPTICAL_DARK", "NO_FREE_VIEW"} <= codes
    assert alpha["current"]["radar"]["share_below_minimum"] == 1.0
    assert alpha["no_free_view_share"] == 0.5
    assert alpha["priority"] == pytest.approx(9.5 * (0.5 + 0.25 * 0.5), abs=0.001)
    assert bravo["flags"] == [] and bravo["priority"] == 0
    assert any("NISAR" in a for a in alpha["alternatives"])
    assert out["run"]["baseline_years"] == [2024, 2025]
    assert out["run"]["minimum"] == 3


def test_report_has_provenance_and_no_shapes(tmp_path):
    out = run(tmp_path, FakeCatalogue(table()))
    report.assert_no_shapes(out)
    alpha = out["areas"][0]
    assert {p["source"] for p in alpha["provenance"]} == {"sentinel-1", "sentinel-2"}
    assert all("bbox" not in p["query"] for p in alpha["provenance"])
    md = (tmp_path / "local" / "reports" / "gapwatch_2026-03-31.md").read_text()
    assert "Alpha (AAA)" in md and "What may still be used" in md
    assert "-40" not in md and "-19" not in md


def test_paging_is_followed(tmp_path):
    fake = FakeCatalogue(table())
    run(tmp_path, fake)
    assert any(call.get("token") for call in fake.calls)


def test_changes_since_previous_run(tmp_path):
    t = table()
    run(tmp_path, FakeCatalogue(t), end="2026-03-31")
    # Next run: radar comes back over Alpha.
    t[("sentinel-1-grd", 2026)] = months(2026, AAA, day=20) + months(2026, AAA, day=25) + months(2026, BBB)
    out = run(tmp_path, FakeCatalogue(t), end="2026-04-07")
    assert out["changes"]["previous_run"] == "2026-03-31"
    assert "RADAR_DARK" in out["changes"]["cleared"]["AAA"]


def test_local_folder_is_required(tmp_path):
    with pytest.raises(SystemExit):
        main(["run", "--watchlist", str(watchlist(tmp_path)), "--local", str(tmp_path / "cache"),
              "--out", str(tmp_path / "out")], transport=FakeCatalogue({}))


def test_report_refuses_shapes():
    with pytest.raises(ValueError):
        report.assert_no_shapes({"areas": [{"geometry": {}}]})


def test_minimum_and_summary():
    assert assess.minimum_looks(90) == 3 and assess.minimum_looks(10) == 1
    s = coverage.summarise([0, 1, 3, 5], minimum=3)
    assert s["share_below_minimum"] == 0.5 and s["share_with_none"] == 0.25


def test_drop_needs_a_real_baseline():
    now = {"radar": {"cells": 4, "median": 0, "share_below_minimum": 0.0, "minimum": 3}}
    flags = assess.flags_for(now, {"radar": [{"cells": 4, "median": 1}]}, joint_blind=0.0)
    assert not any(f.code == "RADAR_DROP" for f in flags)


def test_watchlist_rejects_unknown_columns(tmp_path):
    path = tmp_path / "w.csv"
    path.write_text("iso3,name,stake,stake_label,stake_source,lat\nAAA,A,1,x,y,0\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_watchlist(path)


def test_shipped_watchlist_loads():
    from pathlib import Path
    areas = load_watchlist(Path(__file__).resolve().parents[1] / "data" / "watchlist.csv")
    assert len(areas) == 36 and len({a.iso3 for a in areas}) == 36


def test_flagged_rows_sort_above_quiet_ones_at_equal_priority():
    from gapwatch.assess import sort_key
    rows = [
        {"iso3": "AAA", "priority": 0.0, "stake": 5.0, "flags": []},
        {"iso3": "BBB", "priority": 0.0, "stake": 3.0, "flags": [{"code": "OPTICAL_DARK"}]},
        {"iso3": "CCC", "priority": 1.2, "stake": 2.0, "flags": [{"code": "RADAR_DARK"}]},
    ]
    assert [r["iso3"] for r in sorted(rows, key=sort_key)] == ["CCC", "BBB", "AAA"]
