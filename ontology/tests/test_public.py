"""The public toolkit, run on the repository's own committed files."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from hontology.public import Toolkit, parse_period
from hontology.queries import readiness

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def kit():
    return Toolkit(ROOT)


def test_only_full_tier_findings_are_public(kit):
    full = {r["finding"] for r in readiness(kit.graph) if r["tier"] == "full" and not r["why_not"]}
    assert set(kit.public_ids()) == full
    for f in kit.findings():
        assert f["sources"], f["id"]
        assert any(c["result"] == "pass" for c in f["checks"]), f["id"]


def test_leave_out_list_applies_to_every_row(kit):
    codes = {e["iso3"] for e in kit.left_out}
    rows = kit.coverage_rows()
    assert rows and not codes & {r["iso3"] for r in rows}
    with pytest.raises(KeyError):
        kit.coverage("PSE")


def test_coverage_answer_matches_the_ledger(kit):
    with open(ROOT / "gapwatch/ledger/ledger.csv", encoding="utf-8") as fh:
        row = next(r for r in csv.DictReader(fh) if r["iso3"] == "SDN" and r["year"] == "2024" and r["quarter"] == "1")
    got = kit.coverage("sudan", "2024Q1")
    assert got["sentinel1_share_under_3_passes"] == float(row["share_below_minimum"])
    assert got["sentinel1_dark"] is (float(row["share_below_minimum"]) >= 0.25)
    assert f"{round(100 * float(row['share_below_minimum']))}%" in got["answer"]
    assert got["source_files"][0]["path"] == "gapwatch/ledger/ledger.csv"


@pytest.mark.parametrize("text", ["2024 Q1", "2024Q1", "2024-Q1", "2024-1", "2024 q1"])
def test_periods(text):
    assert parse_period(text) == "2024 Q1"


def test_export_writes_country_files_without_positions(kit, tmp_path):
    written = kit.write(tmp_path)
    assert {"findings.json", "coverage.csv", "coverage.json", "countries.json"} <= set(written)
    codes = [c["iso3"] for c in json.loads((tmp_path / "countries.json").read_text())]
    assert all((tmp_path / "coverage" / f"{c}.json").exists() for c in codes)
    with open(tmp_path / "coverage.csv", encoding="utf-8") as fh:
        header = next(csv.reader(fh))
    assert not {"lat", "lon", "latitude", "longitude", "geometry"} & set(header)


def test_added_countries_match_the_world_ledger(kit):
    with open(ROOT / "gapwatch/ledger/world/ledger.csv", encoding="utf-8") as fh:
        world = {(r["iso3"], f"{r['year']} Q{r['quarter']}"): r for r in csv.DictReader(l for l in fh if not l.startswith("#"))}
    added = [r for r in kit.coverage_rows() if r["iso3"] in kit.added]
    assert added and {r["ledger"] for r in added} == {"gapwatch/ledger/world/ledger.csv"}
    for r in added:
        w = world[(r["iso3"], r["period"])]
        assert r["sentinel1_share_under_3_passes"] == float(w["share_below_minimum"])
        assert not [k for k in r if k.endswith("_passes") and "median" not in k and "share" not in k]  # counts of the search box
