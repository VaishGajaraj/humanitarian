"""Tests run on the repository's own committed files; nothing here is made up except
the deliberately bad values that the checks must refuse."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from hontology import actions as A
from hontology.graph import Graph
from hontology.ingest import ingest
from hontology.policy import decide
from hontology.queries import area_events, claim_context, readiness, search, source_impact
from hontology.schema import SchemaError, to_pg
from hontology.store import Refused, Store

ROOT = Path(__file__).resolve().parents[2]
POST = "posts/drafts/02-the-war-europes-free-radar-didnt-see.md"


@pytest.fixture()
def store(tmp_path):
    home = tmp_path / "ontology"
    (home / "log").mkdir(parents=True)
    shutil.copy(ROOT / "ontology/log/main.jsonl", home / "log/main.jsonl")
    return Store(ROOT, home)


def test_ingest_builds_a_valid_graph_from_committed_files():
    g = ingest(ROOT)
    assert g.validate() == []
    assert len(g.all("Finding")) == len(list((ROOT / "site/views").glob("*.json")))
    assert len(g.all("Event")) == 165  # 55 reported, 110 control windows in sudan_radar/data
    for (t, k), props in g.objects.items():
        assert not {"lat", "lon", "latitude", "longitude", "geometry", "coordinates"} & set(props)


def test_committed_log_replays_and_schema_file_is_current(store):
    assert store.check() == []
    assert (ROOT / "ontology/schema.pg").read_text(encoding="utf-8") == to_pg()


def test_schema_refuses_untyped_and_unsafe_writes():
    g = Graph()
    with pytest.raises(SchemaError):
        g.put("Area", {"id": "SDN", "level": "country", "name": "Sudan", "extra": "blob"})
    with pytest.raises(SchemaError):
        g.put("Area", {"id": "SDN", "level": "planet", "name": "Sudan"})
    with pytest.raises(ValueError):
        pair = ", ".join(["1.2345", "2.3456"])  # built at run time so no pair sits in the file
        g.put("Area", {"id": "SDN", "level": "country", "name": f"near {pair}"})
    with pytest.raises(SchemaError):
        g.put("Area", {"id": "SDN", "level": "country", "name": "Sudan", "lat": "13"})
    with pytest.raises(SchemaError):
        g.link("IN_AREA", "no-such-event", "SDN")


def test_policy():
    assert decide("agent", "verify_stats", "branch")[0]
    assert not decide("agent", "verify_stats", "main")[0]
    assert not decide("agent", "approve_post", "branch")[0]
    assert decide("owner", "approve_post", "branch")[0]
    assert not decide("agent", "merge", "main")[0]
    assert decide("reviewer", "merge", "main")[0]
    assert not decide("stranger", "verify_stats", "branch")[0]


def test_post_guardrail_needs_a_current_passing_check(store):
    g = store.main()
    # sudan-fire has only an area-level log, never a check by name
    with pytest.raises(A.PreconditionError):
        A.run("attach_claim_to_post", {"post": POST, "finding": "sudan-fire"}, g, ROOT)
    # first-image was recomputed and its cited sources reread, so it passes in full...
    assert A.publishable(g, "first-image") == []
    assert A.tier(g, "first-image") == "full"
    # ...until its wording changes after the check
    changed = g.copy()
    f = changed.objects[("Finding", "first-image")]
    f["digest"] = "0000000000000000"
    assert "its text changed after the last passing check" in A.publishable(changed, "first-image")


def test_checked_means_rerun_plus_cited_source(store):
    g = store.main()
    # first-image was rerun and its sources reread since its text last changed. radar-crisis was too,
    # but its text was corrected on 26 Dec, so its old checks no longer count
    assert A.tier(g, "first-image") == "full"
    assert A.tier(g, "radar-crisis") is None
    # people-dark failed its reread on 18 Dec (old city populations). Rewritten on 19 Dec from the
    # GHSL grid, its new text was rerun and reread: the failure was on the old text, so it no
    # longer counts, and the new checks decide
    assert A.tier(g, "people-dark") == "full" and A.publishable(g, "people-dark") == []
    assert any(v["result"] == "fail" and v["method"] == "citation_reread"
               for v in (g.get("Validation", vid) for vid in g.into("VALIDATES", "people-dark")))
    # one kind alone counts, at the lower tier, only where the other is recorded as not possible
    edits = A.run("record_validation", {"finding": "sudan-fire", "date": "2026-12-23", "method": "citation_reread",
                                        "result": "pass", "note": "test"}, g, ROOT)
    one = A.apply(g, edits)
    assert A.tier(one, "sudan-fire") is None
    assert "no passing rerun of its figures, and none recorded as not possible" in A.publishable(one, "sudan-fire")
    edits = A.run("record_validation", {"finding": "sudan-fire", "date": "2026-12-23", "method": "rerun_from_source",
                                        "result": "not_possible", "note": "test"}, one, ROOT)
    assert A.tier(A.apply(one, edits), "sudan-fire") == "single"


def test_branch_stage_diff_merge(store):
    with pytest.raises(Refused):
        store.stage("t", "approve_post", {"post": POST}, "agent")
    store.stage("t", "link_preregistration",
                {"finding": "radar-crisis", "preregistration": "sudan_radar/docs/preregistration.md"}, "agent")
    assert store.diff("t")["links_added"] == ["TESTS: radar-crisis -> sudan_radar/docs/preregistration.md"]
    with pytest.raises(Refused):
        store.merge("t", "agent")
    assert store.merge("t", "reviewer") == 1
    assert "sudan_radar/docs/preregistration.md" in store.rebuild().out("TESTS", "radar-crisis")


def test_merge_refuses_when_main_changed_under_the_branch(store, monkeypatch):
    store.stage("t", "record_correction", {"finding": "radar-crisis", "date": "2026-12-18", "kind": "corrected",
                                           "text": "test wording", "doc": "gapwatch/VALIDATION.md"}, "agent")
    real = store.rebuild

    def moved():
        g = real()
        g.objects[("Finding", "radar-crisis")]["text"] += " (reworded)"
        return g

    monkeypatch.setattr(store, "rebuild", moved)
    with pytest.raises(Refused, match="changed on main"):
        store.merge("t", "reviewer")
    assert (store.branches / "t.jsonl").exists()  # nothing written


def test_queries_on_real_data(store):
    g = store.main()
    ctx = claim_context(g, "sudan-fire")
    assert ctx["corrections"] and ctx["validations"][0]["scope"] == "area"
    assert "yale-hrl-2026-03-razing" in [s["id"] for s in ctx["sources"]]
    assert {r["finding"] for r in readiness(g) if not r["why_not"]} >= {"first-image"}
    assert "radar-crisis" in source_impact(g, "mpc-sentinel-1-grd")["findings"]
    sdn = area_events(g, "SDN")
    assert sdn["events"] == {"burned": 55, "control": 110} and sdn["reported_without_a_control"] == []
    assert search(g, "burned villages fire")[0]["id"] == "sudan-fire"
    json.dumps(ctx)


def test_a_later_failure_takes_checked_away(store):
    g = store.main()
    assert A.tier(g, "people-dark") == "full"
    edits = A.run("record_validation", {"finding": "people-dark", "date": "2026-12-23", "method": "rerun_from_source",
                                        "result": "fail", "note": "test"}, g, ROOT)
    failed = A.apply(g, edits)
    assert A.tier(failed, "people-dark") is None
    assert "its latest rerun of its figures failed" in A.publishable(failed, "people-dark")
    # a pass on the same day after the failure restores it
    edits = A.run("record_validation", {"finding": "people-dark", "date": "2026-12-23", "method": "rerun_from_source",
                                        "result": "pass", "note": "test"}, failed, ROOT)
    assert A.tier(A.apply(failed, edits), "people-dark") == "full"


def test_figures_match_whole_numbers_only():
    assert A.figure_in("91%", "Sudan's worst quarter left 91% of its land dark.")
    assert not A.figure_in("1%", "Sudan's worst quarter left 91% of its land dark.")
    assert not A.figure_in("4", "41 villages")
    assert not A.figure_in("4", "4.5 million")
    assert A.figure_in("143", "NISAR made 143 passes.")
    assert A.figure_in("5.7%", "about 5.7%, ")
    # a signed figure must be recomputed with its sign
    assert not A.figure_in("0.020", "a change of -0.020")
    assert not A.figure_in("0.000", "a mean change of +0.000")
    assert A.figure_in("+0.000", "a mean change of +0.000")


def test_a_figure_listed_as_stat_and_check_counts_once():
    tile = {"label": "Matched", "dataset": "d", "where": {"m": "Yes"}, "col": "s", "agg": "count", "format": "int"}
    same = dict(tile, label="State-years that matched")
    other = dict(tile, where={"m": "No"})
    figs = A.figure_specs([tile, other], [same])
    # the duplicate stat is dropped and the check kept; a different filter is a different figure
    assert [(f["where"]["m"], kind) for f, kind in figs] == [("No", "stat"), ("Yes", "check")]


def test_merge_rechecks_each_staged_role(store):
    store.stage("t", "link_preregistration",
                {"finding": "radar-crisis", "preregistration": "sudan_radar/docs/preregistration.md"}, "agent")
    path = store.branches / "t.jsonl"
    call = json.loads(path.read_text(encoding="utf-8"))
    call["role"] = "reviewer"  # a reviewer may merge but may not stage anything
    path.write_text(json.dumps(call) + "\n", encoding="utf-8")
    with pytest.raises(Refused, match="may not run"):
        store.merge("t", "owner")
    assert path.exists()


def test_a_source_table_counts_only_the_rows_a_finding_names(store):
    g = store.main()
    ids = [s["id"] for s in claim_context(g, "sudan-fire")["sources"]]
    assert "yale-hrl-2026-03-razing" in ids and "yale-hrl-2024-10-kutum" in ids
    assert "cir-2026-04-south-kordofan" not in ids
    assert "sudan-fire" not in source_impact(g, "cir-2026-04-south-kordofan")["findings"]


def test_a_stated_figure_the_data_no_longer_gives_fails_the_rerun(store):
    g = store.main()
    edits = A.run("verify_stats", {"finding": "geolocate", "date": "2026-12-19"}, g, ROOT)
    assert [e["props"]["result"] for e in edits if e["op"] == "put"] == ["pass"]
    # same data, but a text that no longer states the figures its checks recompute
    changed = g.copy()
    changed.objects[("Finding", "geolocate")]["text"] = "A clue search rarely places footage on its own."
    changed.objects[("Finding", "geolocate")]["caveats"] = []
    edits = A.run("verify_stats", {"finding": "geolocate", "date": "2026-12-19"}, changed, ROOT)
    put = [e["props"] for e in edits if e["op"] == "put"][0]
    n = len(json.loads((ROOT / "site/views/geolocate.json").read_text(encoding="utf-8"))["checks"])
    assert put["result"] == "fail" and f"{n} of the {n} it states do not" in put["note"]
