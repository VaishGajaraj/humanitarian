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


def test_answer_says_yes_when_radar_was_watching_and_keeps_small_shares():
    """Same question and words as the site's lookup: "Yes" means free radar could see."""
    row = {"name": "Testland", "period": "2024 Q1", "sentinel1_dark": False,
           "sentinel1_share_under_3_passes": 0.003, "nisar_share_under_3_passes": None}
    text = Toolkit.sentence(row)
    assert text.startswith("Yes. Free Sentinel-1 radar could see Testland") and "0.3% of its land" in text
    dark = Toolkit.sentence(dict(row, sentinel1_dark=True, sentinel1_share_under_3_passes=0.6,
                                       nisar_share_under_3_passes=0.0))
    assert dark.startswith("Not well. Free Sentinel-1 radar was dark over Testland") and "60% of its land" in dark
    assert dark.endswith("NISAR left 0% of the land under 3.")
    js = (ROOT / "site/static/lookup.js").read_text(encoding="utf-8")
    assert '"Yes. Free Sentinel-1 radar could see "' in js and '"Not well. Free Sentinel-1 radar was dark over "' in js


def test_spells_match_the_ledger_s_own_spell_table(kit):
    """The toolkit and gapwatch share one run rule (hcommon.runs); check the toolkit's
    spells against the spell table gapwatch committed beside the crisis ledger."""
    with open(ROOT / "gapwatch/ledger/spells.csv", encoding="utf-8") as fh:
        want = {(r["iso3"], r["from"], r["to"], int(r["quarters"]), float(r["worst_share"]))
                for r in csv.DictReader(fh) if kit.allowed(r)}
    got = {(s["iso3"], s["from"], s["to"], s["quarters"], s["worst_share"])
           for s in kit.spells() if s["iso3"] not in kit.added}
    assert got == want


def test_changes_mark_the_edges_of_every_spell(kit):
    changes = {(c["iso3"], c["period"], c["change"]) for c in kit.changes()}
    for s in kit.spells():
        first = kit.coverage(s["iso3"])["quarters"][0]["period"]
        if s["from"] != first:
            assert (s["iso3"], s["from"], "went dark") in changes
        if not s["ongoing"]:
            year, q = s["to"].split(" Q")
            after = f"{int(year) + int(q) // 4} Q{int(q) % 4 + 1}"
            assert (s["iso3"], after, "came back") in changes
    assert len(changes) == len(kit.changes())


def test_dark_lists_only_dark_countries_in_that_quarter(kit):
    got = kit.dark("2024 Q1")
    assert got and all(r["sentinel1_share_under_3_passes"] >= 0.25 for r in got)
    assert {r["iso3"] for r in got} == {r["iso3"] for r in kit.coverage_rows()
                                        if r["period"] == "2024 Q1" and r["sentinel1_dark"]}
