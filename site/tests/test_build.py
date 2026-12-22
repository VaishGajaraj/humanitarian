"""Checks for site/build.py.

The unit tests point the builder at a temporary folder holding small made-up tables, so
that each refusal can be tested on its own. Nothing here is published; the real pages
are checked by ``test_every_view_builds``, which reads only committed results.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

SITE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SITE))

import build  # noqa: E402

CONFIG = json.loads((SITE / "site.json").read_text(encoding="utf-8"))
CONFIG.update(repo_url="https://github.com/example/repo", commit="abc", built="2026-01-01")


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A folder with no .git, so the tracked-file check is skipped and stamps say uncommitted."""
    monkeypatch.setattr(build, "ROOT", tmp_path)
    (tmp_path / "doc.md").write_text("Share 40% across 3 areas.\n", encoding="utf-8")
    (tmp_path / "a.csv").write_text("iso3,quarter,share\nAAA,2024Q1,0.4\nBBB,2024Q1,0.02\n", encoding="utf-8")
    (tmp_path / "b.csv").write_text("iso3,quarter,share\nAAA,2024Q2,0.5\n", encoding="utf-8")
    return tmp_path


def view(**over) -> dict:
    base = {"id": "v", "tool": "t", "group": "G", "title": "A test view",
            "question": "How much?", "finding": {"text": "Share was 40%.", "label": "confirmed", "from": "doc.md"},
            "datasets": [{"id": "d", "path": "a.csv", "columns": ["iso3", "share"]}],
            "tables": [{"dataset": "d", "title": "Rows", "columns": [{"col": "iso3"}, {"col": "share", "format": "pct"}]}]}
    base.update(over)
    return base


def make(v: dict):
    return build.build_view(v, build.Names(), build.WorldMap(Path("/nonexistent"), enabled=False), CONFIG)


def test_every_view_builds():
    built = build.build(None)
    assert built, "no views found"
    for b in built:
        assert b.status == "live", f"{b.view['id']} is {b.status}"


def test_minimal_view_builds(repo):
    b = make(view())
    assert "A test view" in b.html and "Share was 40%." in b.html


def test_refuses_position_column(repo):
    (repo / "pos.csv").write_text("name,lat,lon\nx,1,2\n", encoding="utf-8")
    v = view(datasets=[{"id": "d", "path": "pos.csv", "columns": ["name", "lat"]}])
    with pytest.raises(build.ViewError, match="position"):
        make(v)


def test_refuses_coordinates_in_a_cell(repo):
    pair = f"{0.5:.4f}, {-30.0:.4f}"  # open Atlantic; written out at run time so no pair sits in the file
    (repo / "c.csv").write_text(f'name,note\nx,"seen at {pair}"\n', encoding="utf-8")
    v = view(datasets=[{"id": "d", "path": "c.csv", "columns": ["name", "note"]}])
    with pytest.raises(ValueError, match="coordinate"):
        make(v)


def test_refuses_made_up_cell(repo):
    (repo / "m.csv").write_text("name,note\nx,synthetic run\n", encoding="utf-8")
    v = view(datasets=[{"id": "d", "path": "m.csv", "columns": ["name", "note"]}])
    with pytest.raises(build.ViewError, match="made-up"):
        make(v)


def test_refuses_missing_label(repo):
    with pytest.raises(build.ViewError, match="label"):
        make(view(finding={"text": "Share was 40%.", "from": "doc.md"}))


def test_refuses_number_not_in_cited_docs(repo):
    with pytest.raises(build.ViewError, match="55"):
        make(view(finding={"text": "Share was 55%.", "label": "likely", "from": "doc.md"}))


def test_checks_short_finding_too(repo):
    finding = {"text": "Share was 40%.", "short": "Up to 70%.", "label": "likely", "from": "doc.md"}
    with pytest.raises(build.ViewError, match="70"):
        make(view(finding=finding))


def test_missing_file_gives_an_empty_state(repo):
    v = view(datasets=[{"id": "d", "path": "not-yet.csv", "columns": ["iso3"]}], tables=[],
             waiting_for="The run has not finished.")
    b = make(v)
    assert "No real data yet" in b.html and "The run has not finished." in b.html


def test_several_files_read_as_one_table(repo):
    spec = {"id": "d", "path": ["a.csv", "b.csv"], "columns": ["iso3", "quarter", "share"]}
    data = build.load_dataset(spec, build.Names(), {})
    assert len(data.rows) == 3 and len(data.stamps) == 2


def test_derive_one_minus_and_period(repo):
    spec = {"id": "d", "path": "a.csv", "columns": ["period", "unseen"],
            "derive": [{"op": "period", "out": "period", "from": "quarter"},
                       {"op": "one_minus", "out": "unseen", "column": "share"}]}
    data = build.load_dataset(spec, build.Names(), {})
    assert data.rows[0] == {"period": "2024 Q1", "unseen": 0.6}


def test_share_bins_match_the_script():
    script = (SITE / "static" / "site.js").read_text(encoding="utf-8")
    edges = ", ".join(f"{e:.2f}" for e in build.SHARE_EDGES)
    assert f"[{edges}]" in script


def test_view_ids_match_file_names():
    for path in (SITE / "views").glob("*.json"):
        assert json.loads(path.read_text(encoding="utf-8"))["id"] == path.stem


NOTICE = {"kind": "corrected", "date": "2026-01-02", "text": "Share was 40% before a check.", "from": "doc.md"}


def test_notice_shows_above_the_finding(repo):
    html = make(view(notices=[NOTICE])).html
    assert 'class="notice corrected"' in html and "2 Jan 2026" in html
    assert html.index('class="notice') < html.index('class="finding"')


def test_notice_marks_the_index_card(repo):
    b = make(view(notices=[NOTICE], group=CONFIG["groups"][0]))
    assert 'class="state corrected"' in build.index_page([b], CONFIG)


def test_front_page_links_each_topic_and_pages_say_their_topic(repo):
    group = CONFIG["groups"][0]
    b = make(view(group=group, tool="code_folder_name"))
    index = build.index_page([b], CONFIG)
    anchor = build.group_anchor(group)
    assert f'href="#{anchor}"' in index and f'id="{anchor}"' in index and "1 page<" in index
    # the topic, not the code folder's name, heads the page and its breadcrumb
    assert "code_folder_name" not in b.html and "code_folder_name" not in index
    assert f'index.html#{anchor}"' in b.html


def test_group_anchor():
    assert build.group_anchor("US aid") == "g-us-aid"
    assert build.group_anchor("Tests against confirmed harm") == "g-tests-against-confirmed-harm"


def test_refuses_notice_with_bad_kind(repo):
    with pytest.raises(build.ViewError, match="kind"):
        make(view(notices=[{**NOTICE, "kind": "updated"}]))


def test_refuses_notice_without_a_record(repo):
    with pytest.raises(build.ViewError, match="from"):
        make(view(notices=[{k: val for k, val in NOTICE.items() if k != "from"}]))


def test_refuses_notice_number_not_in_its_record(repo):
    with pytest.raises(build.ViewError, match="not in the"):
        make(view(notices=[{**NOTICE, "text": "Share was 55% before a check."}]))


def test_full_file_linked_once_when_two_tables_read_it(repo):
    v = view(datasets=[{"id": "d", "path": "a.csv", "columns": ["iso3", "share"]},
                       {"id": "e", "path": "a.csv", "columns": ["iso3"]}])
    html = make(v).html
    assert html.count(">full file</a>") == 1 and "full file linked above" in html


def test_scroll_boxes_are_reachable_by_keyboard(repo):
    html = make(view()).html
    assert 'class="scroll">' not in html
    assert 'class="scroll" tabindex="0" role="region" aria-label="Rows, table"' in html


def test_public_edition_holds_only_gated_findings_and_leaves_rows_out(tmp_path):
    kit = build.public_toolkit()
    gated = set(kit.public_ids())
    try:
        built = build.build(tmp_path / "out", use_map=False, public=True)
    finally:
        build.LEAVE_OUT = None
    assert {b.view["id"] for b in built} == gated
    out = tmp_path / "out"
    assert (out / "data.html").exists() and (out / "api" / "findings.json").exists()
    left_codes = {e["iso3"] for e in kit.left_out}
    for f in (out / "data").rglob("*.csv"):
        text = f.read_text(encoding="utf-8")
        assert not any(f"{c}," in text for c in left_codes), f
    findings = json.loads((out / "api" / "findings.json").read_text())["findings"]
    assert {f["id"] for f in findings} == gated


def test_whole_numbers_keep_their_zeros(repo):
    # doc.md says 3 areas; "30" must not pass as "3"
    with pytest.raises(build.ViewError, match="30"):
        make(view(finding={"text": "Share was 40% across 30 areas.", "label": "likely", "from": "doc.md"}))
    # but "40.0" may stand for the source's "40"
    make(view(finding={"text": "Share was 40.0%.", "label": "likely", "from": "doc.md"}))


def _commit(repo, when: str, *paths: str) -> None:
    import os
    import subprocess
    env = dict(os.environ, GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when, GIT_AUTHOR_NAME="t",
               GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
    subprocess.run(["git", "add", *paths], cwd=repo, check=True, env=env)
    subprocess.run(["git", "commit", "-qm", "x"], cwd=repo, check=True, env=env)


@pytest.fixture
def git_repo(repo):
    import subprocess
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    (repo / "site" / "views").mkdir(parents=True)
    (repo / "site" / "views" / "v.json").write_text("{}", encoding="utf-8")
    _commit(repo, "2026-01-01T10:00:00Z", ".")
    return repo


def test_doc_changed_after_the_view_is_stale(git_repo):
    (git_repo / "doc.md").write_text("Share 40% across 3 areas, revised.\n", encoding="utf-8")
    _commit(git_repo, "2026-01-05T10:00:00Z", "doc.md")
    b = make(view())
    assert [d["path"] for d in b.stale] == ["doc.md"]
    assert 'class="stale"' in b.html and "5 Jan 2026" in b.html


def test_checked_after_the_change_clears_stale(git_repo):
    (git_repo / "doc.md").write_text("Share 40% across 3 areas, revised.\n", encoding="utf-8")
    _commit(git_repo, "2026-01-05T10:00:00Z", "doc.md")
    b = make(view(checked="2026-01-05"))
    assert b.stale == [] and "Page last checked against its sources 5 Jan 2026" in b.html
    assert make(view(checked="2026-01-04")).stale


def test_unchanged_doc_is_not_stale(git_repo):
    assert make(view()).stale == []


def test_refuses_bad_checked_date(repo):
    with pytest.raises(build.ViewError, match="checked"):
        make(view(checked="19 Dec"))


def test_public_build_does_not_leave_its_row_filter_behind():
    build.build(None, public=True)
    assert build.LEAVE_OUT is None


def test_stat_where_lists_rules_mean_and_grouped_ratio(repo):
    (repo / "c.csv").write_text("iso3,quarter,flown,seen\nAAA,2024Q1,100,10\nBBB,2024Q1,300,50\n"
                                "AAA,2024Q2,100,40\nBBB,2024Q2,100,0\n", encoding="utf-8")
    spec = {"id": "d", "path": "c.csv", "columns": ["iso3", "quarter", "flown", "seen"]}
    data = {"d": build.load_dataset(spec, build.Names(), {})}
    value = lambda **item: build.stat_value({"label": "x", "dataset": "d", "col": "seen", **item}, data)
    assert value(where={"quarter": ["2024Q1"]}, agg="sum") == 60
    assert value(where={"seen": {"gt": 5}}, agg="count") == 3
    assert value(agg="mean") == 25
    # area-weighted share per quarter: 60/400 = 0.15 and 40/200 = 0.2
    ratio = {"num": "seen", "den": "flown", "by": "quarter"}
    assert value(ratio=ratio, agg="min") == 0.15 and value(ratio=ratio, agg="max") == 0.2
    with pytest.raises(build.ViewError):
        value(ratio=ratio)
    with pytest.raises(build.ViewError):
        value(ratio=ratio, agg="sum")
    assert value(agg="median") == 25 and value(where={"seen": {"lt": 10}}, agg="count") == 1
    assert build.fmt(0.0003, "signed3") == "+0.000" and build.fmt(-0.25, "signed4") == "-0.2500"


def test_a_check_that_no_longer_computes_fails_the_build(repo):
    with pytest.raises(build.ViewError):
        make(view(checks=[{"label": "Share", "dataset": "d", "col": "share", "where": {"iso3": "ZZZ"}}]))


def test_aggregate_melt_and_change(repo):
    (repo / "m.csv").write_text("place,kind,before,after\nA,x,100,50\nA,y,,\nB,x,300,330\n", encoding="utf-8")
    spec = {"id": "d", "path": "m.csv", "aggregate": {"by": ["place"], "sum": ["before", "after"], "sort_desc": "before"},
            "then_derive": [{"op": "change", "out": "change", "from": "before", "to": "after"}],
            "columns": ["place", "before", "after", "change"]}
    rows = build.load_dataset(spec, build.Names(), {}).rows
    assert [r["place"] for r in rows] == ["B", "A"]
    assert rows[0]["change"] == 0.1 and rows[1]["change"] == -0.5
    long = {"id": "l", "path": "m.csv", "aggregate": {"by": ["kind"], "sum": ["before"]},
            "melt": {"keep": ["kind"], "columns": {"before": "Before"}, "name": "when", "value": "amount"},
            "columns": ["kind", "when", "amount"]}
    rows = build.load_dataset(long, build.Names(), {}).rows
    assert {(r["kind"], r["amount"]) for r in rows} == {("x", 400), ("y", None)}  # all missing stays missing


def test_unknown_derive_op_is_refused_even_with_no_rows(repo):
    (repo / "e.csv").write_text("a,b\n", encoding="utf-8")
    with pytest.raises(build.ViewError, match="unknown derive op"):
        build.load_dataset({"id": "d", "path": "e.csv", "derive": [{"op": "nope"}], "columns": []}, build.Names(), {})


def test_descending_table_sort_keeps_missing_rows_last(repo):
    (repo / "n.csv").write_text("iso3,share\nAAA,0.1\nBBB,\nCCC,0.9\n", encoding="utf-8")
    v = view(datasets=[{"id": "d", "path": "n.csv", "columns": ["iso3", "share"]}],
             tables=[{"dataset": "d", "title": "Rows", "sort": "-share", "columns": [{"col": "iso3"}, {"col": "share", "format": "pct"}]}])
    html = make(v).html
    assert html.index("CCC") < html.index("AAA") < html.index("BBB")


def test_money_format():
    assert build.fmt(3_877_000_000, "usd_m") == "$3,877M"
    assert build.fmt(-22_305, "usd_m") == "$0M" and build.fmt(240_000, "usd_m") == "under $1M"
    assert build.fmt(-0.4209, "change") == "-42%" and build.fmt(0.05, "change") == "+5%"


def test_row_labels_get_room_for_the_longest_name():
    assert build.label_width({}, ["Guam and Northern Marianas waters"], 150) >= 7 * 33
    assert build.label_width({}, ["Chad"], 150) == 150
    assert build.label_width({"label_width": 90}, ["Guam and Northern Marianas waters"], 150) == 90


def test_dataset_from_a_report_table(repo):
    (repo / "r.md").write_text("# R\n\n## The numbers\n\n| Set | Places | Flagged |\n|---|---:|---|\n"
                               "| North, burned | 41 | 23 (56%) |\n| North, shifted 5 km | 164 | 18 (11%) |\n", encoding="utf-8")
    spec = {"id": "d", "path": "r.md", "table": "The numbers",
            "derive": [{"op": "split", "column": "Set", "out": ["area", "kind"]},
                       {"op": "first_number", "out": "flagged", "column": "Flagged"},
                       {"op": "ratio", "out": "share", "num": "flagged", "den": "Places"}],
            "columns": ["area", "kind", "flagged", "share"]}
    rows = build.load_dataset(spec, build.Names(), {}).rows
    assert rows[0] == {"area": "North", "kind": "burned", "flagged": 23, "share": 0.561}
    with pytest.raises(build.ViewError, match="heading"):
        build.load_dataset({**spec, "table": "Missing"}, build.Names(), {})
    with pytest.raises(build.ViewError, match="table"):
        build.load_dataset({k: val for k, val in spec.items() if k != "table"}, build.Names(), {})


def test_json_table_keyed_by_name_and_fall_format(repo):
    (repo / "t.json").write_text('{"tests": {"a": {"n": 3}, "b": {"n": 5}}}', encoding="utf-8")
    spec = {"id": "d", "path": "t.json", "records": "tests", "columns": ["key", "n"]}
    data = build.load_dataset(spec, build.Names(), {})
    assert data.rows == [{"key": "a", "n": 3}, {"key": "b", "n": 5}]
    assert build.fmt(-0.396, "fall") == "40%" and build.fmt(0.12, "fall") == "-12%"


def test_bars_with_falls_draw_left_of_a_zero_line():
    """A change chart: falls extend left from zero, rises right, on one scale (made-up values)."""
    stamp = build.FileStamp("x.csv", "uncommitted", "", "")
    rows = [{"place": "A", "land": "Fields", "change": -0.2}, {"place": "A", "land": "Other", "change": 0.1}]
    data = build.Dataset("d", "x.csv", rows, ["place", "land", "change"], stamp)
    chart = {"type": "bars", "dataset": "d", "category": "place", "group": "land", "value": "change",
             "format": "points", "title": "T"}
    svg, _, table = build.chart_bars(chart, data)
    import re
    bars = re.findall(r'<rect class="bar s\d" x="([\d.]+)" y="[\d.]+" width="([\d.]+)"', svg)
    axis = float(re.search(r'<line class="axis" x1="([\d.]+)"', svg).group(1))
    (fall_x, fall_w), (rise_x, rise_w) = [(float(x), float(w)) for x, w in bars]
    assert abs(fall_x + fall_w - axis) < 0.2 and abs(rise_x - axis) < 0.2
    assert abs(fall_w - 2 * rise_w) < 0.5  # same scale both ways
    assert "-20 points" in svg and "+10 points" in svg
    assert [r[-1] for r in table] == ["-20 points", "+10 points"]


def test_points_format():
    assert build.fmt(0.27, "points") == "+27 points"
    assert build.fmt(-0.006, "points") == "-0.6 points"
    assert build.fmt(0.0, "points") == "0 points"


def test_pages_url_follows_the_repository_name():
    # after a rename the site address and the sample command follow the new name
    assert build.pages_url("VaishGajaraj/nightjar") == "https://vaishgajaraj.github.io/nightjar"
    assert build.pages_url("VaishGajaraj/humanitarian") == "https://vaishgajaraj.github.io/humanitarian"
