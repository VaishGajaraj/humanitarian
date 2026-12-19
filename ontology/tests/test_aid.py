"""The aid-rebuild layer, tested on the committed research in aid_rebuild/data. Nothing
here is made up except the deliberately bad record the schema must refuse."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from hontology import aid
from hontology.graph import Graph
from hontology.ingest import ingest
from hontology.schema import SchemaError

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "aid_rebuild/data"


@pytest.fixture(scope="module")
def g():
    return ingest(ROOT)


def test_every_claim_has_one_source_with_an_https_address(g):
    rows = [json.loads(l) for l in (DATA / "claims.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(g.all("Claim")) == len(rows) > 100
    for cid in g.all("Claim"):
        (sid,) = g.out("CLAIM_FROM", cid)
        assert g.get("Source", sid)["url"].startswith("https://")


def test_every_channel_change_and_lesson_rests_on_claims(g):
    assert g.validate() == []
    for chid in g.all("Channel"):
        assert g.out("CHANNEL_EVIDENCE", chid) or g.out("MEASURED_IN", chid)
    for xid in g.all("AidChange"):
        assert g.out("CHANGE_EVIDENCE", xid)
    for lid in g.all("Lesson"):
        assert g.out("SUPPORTED_BY", lid)


def test_rechecks_name_real_claims_and_raise_tiers(g):
    checks = json.loads((DATA / "rechecks.json").read_text(encoding="utf-8"))
    for c in checks:
        claim = g.get("Claim", c["claim"])
        assert claim["rechecked"] == c["date"]
        read, rerun = claim["label"] == "confirmed", c["result"] in ("pass", "corrected")
        expected = "standard" if read and rerun else "lower" if read or rerun else "unchecked"
        assert aid.claim_tier(g, c["claim"]) == expected


def test_lesson_tier_needs_two_sources_for_standard(g):
    for lesson in aid.lessons(g):
        if lesson["tier"] == "standard":
            assert lesson["sources"] >= 2 and lesson["rechecked"] >= 1


def test_rebuild_dossier_for_cambodia_separates_us_restarts_from_rival_pledges(g):
    d = aid.rebuild_dossier(g, "KHM")
    assert "REGION/southeast-asia" in d["regions"]
    assert {c["id"] for c in d["channels"]} >= {"khm:demining", "khm:usaid-bilateral"}
    assert [x["actor"] for x in d["gap_fillers"]] == ["China"]
    assert all(x["kind"] == "gap_pledged" for x in d["gap_fillers"])
    assert d["lessons"]


def test_unknown_area_is_refused_with_the_known_ones(g):
    with pytest.raises(KeyError, match="PHL"):
        aid.rebuild_dossier(g, "ATLANTIS")


def test_channel_with_an_unknown_status_is_refused():
    with pytest.raises(SchemaError):
        Graph().put("Channel", {"id": "x", "name": "x", "sector": "humanitarian", "mechanism": "x",
                                "partner_kind": "ngo", "status": "vibes", "since": "2025"})


def test_no_claim_touches_topics_the_owner_ruled_out():
    text = (DATA / "claims.jsonl").read_text(encoding="utf-8").lower()
    for word in ("israel", "gaza", "west bank"):
        assert word not in text


def test_measured_channels_match_the_committed_table(g):
    import csv
    with (ROOT / "aid_rebuild/fa_ledger/measured_channels.csv").open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    measured = [c for c in g.all("Channel") if g.out("MEASURED_IN", c)]
    assert len(measured) == len(rows)
    for r in rows:
        if r["agency"] == "MCC":
            ch = g.get("Channel", f"{r['country_code'].lower()}:mcc")
            assert ch["basis"] == "disbursements" and ch["status"] == r["status"]
            continue  # its disbursement baseline is not a column; measure.status is tested below
        ch = g.get("Channel", f"{r['country_code'].lower()}:fa:{r['us_category']}")
        ratio = float(r["obl_2025"]) / float(r["obl_base"])
        want = "operating" if ratio >= 0.75 else "reduced" if ratio >= 0.10 else "terminated"
        assert ch["status"] == r["status"] == want
        assert ch["basis"] == "obligations"


def test_measure_rule_and_mcc_split():
    import importlib.util
    spec = importlib.util.spec_from_file_location("measure", ROOT / "aid_rebuild/fa_ledger/measure.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert [m.status(100, x) for x in (75, 74, 10, 9, -1)] == ["operating", "reduced", "reduced", "terminated", "terminated"]
    assert m.status(0, 5) == "operating" and m.status(0, 0) == "paused"


def test_partners_and_ledger_agree():
    """The complete activity file and the sector summary are separate downloads; their totals must match."""
    import csv
    from collections import defaultdict
    slug = {"Peace and Security": "peace_security", "Democracy, Human Rights, and Governance": "democracy_governance",
            "Health": "health", "Education and Social Services": "education_social",
            "Economic Development": "economic_development", "Environment": "environment",
            "Humanitarian Assistance": "humanitarian", "Program Support": "program_support", "Multi-sector": "multi_sector"}
    fa = ROOT / "aid_rebuild/fa_ledger"
    p = defaultdict(float)
    with (fa / "partners.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            p[(r["country_code"], slug[r["us_category"]], r["fiscal_year"])] += float(r["obligations"])
    with (fa / "ledger.csv").open(encoding="utf-8") as fh:
        l = {(r["country_code"], r["us_category"], r["fiscal_year"]): float(r["obligations"]) for r in csv.DictReader(fh)}
    tracked = {c for c, _, _ in p}
    assert p and all(abs(v - l.get(k, 0.0)) <= 2 for k, v in p.items())
    assert all(abs(v - p.get(k, 0.0)) <= 2 for k, v in l.items() if k[0] in tracked and int(k[2]) >= 2022)


def test_dossier_reports_other_donors_and_measured_us_obligations(g):
    d = aid.rebuild_dossier(g, "PHL")
    assert d["us_obligations_measured"]["obl_base"] > d["us_obligations_measured"]["obl_2025"] > 0
    assert any(f["donor"] == "CHN" for f in d["other_donor_flows"])


def test_corrected_claims_keep_their_original_text_in_the_recheck_log():
    checks = json.loads((DATA / "rechecks.json").read_text(encoding="utf-8"))
    for c in checks:
        if c["result"] == "corrected":
            assert c["original"] and c["original"] != ""


def test_activity_totals_count_each_activity_once():
    import csv
    from collections import defaultdict
    with (ROOT / "aid_rebuild/fa_ledger/activities.csv").open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    total = {(r["country_code"], r["fiscal_year"], r["transaction"]): int(r["activities"]) for r in rows if r["managing_agency"] == "ALL"}
    biggest, summed = defaultdict(int), defaultdict(int)
    for r in rows:
        if r["managing_agency"] != "ALL":
            k = (r["country_code"], r["fiscal_year"], r["transaction"])
            biggest[k] = max(biggest[k], int(r["activities"]))
            summed[k] += int(r["activities"])
    assert total and all(biggest[k] <= v <= summed[k] for k, v in total.items())


def test_live_channels_are_fy2026_activities_from_the_activity_table(g):
    import csv
    fa = ROOT / "aid_rebuild/fa_ledger"
    with (fa / "activities.csv").open(encoding="utf-8") as fh:
        acts = {(r["country_code"], r["managing_agency"], r["us_category"], r["partner_category"]): int(r["activities"])
                for r in csv.DictReader(fh) if r["fiscal_year"] == "2026" and r["transaction"] == "disbursements"}
    with (fa / "live_channels.csv").open(encoding="utf-8") as fh:
        live = list(csv.DictReader(fh))
    assert live
    for r in live:
        assert acts[(r["country_code"], r["managing_agency"], r["us_category"], r["partner_category"])] == int(r["activities_fy2026"]) > 0
        assert (r["programmatic"] == "no") == (r["us_category"] == "Program Support")
    d = aid.rebuild_dossier(g, "PHL", ROOT)
    assert d["still_funded_fy2026"] and all(x["us_category"] != "Program Support" for x in d["still_funded_fy2026"])
