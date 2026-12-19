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
        assert g.out("CHANNEL_EVIDENCE", chid)
    for xid in g.all("AidChange"):
        assert g.out("CHANGE_EVIDENCE", xid)
    for lid in g.all("Lesson"):
        assert g.out("SUPPORTED_BY", lid)


def test_rechecks_name_real_claims_and_raise_tiers(g):
    checks = json.loads((DATA / "rechecks.json").read_text(encoding="utf-8"))
    for c in checks:
        claim = g.get("Claim", c["claim"])
        assert claim["rechecked"] == c["date"]
        read, rerun = claim["label"] == "confirmed", c["result"] == "pass"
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
