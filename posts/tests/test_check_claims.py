import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("check_claims", Path(__file__).parents[1] / "check_claims.py")
cc = importlib.util.module_from_spec(spec)
import sys
sys.modules["check_claims"] = cc
spec.loader.exec_module(cc)


def rules(tmp_path, text):
    path = tmp_path / "draft.md"
    path.write_text(text)
    return [p.rule for p in cc.check(path)]


def test_figure_without_label_is_caught_and_years_and_dates_are_not(tmp_path):
    assert rules(tmp_path, "The war began on 15 April 2023 in Khartoum.\n") == []
    assert rules(tmp_path, "Sentinel-1 took 243 images of Kyiv.\n") == ["label"]
    assert rules(tmp_path, "Sentinel-1 took 243 images of Kyiv [likely].\n") == []


def test_confirmed_needs_a_cited_footnote_and_footnotes_must_match(tmp_path):
    assert rules(tmp_path, "It took 243 [confirmed].\n") == ["source"]
    ok = "It took 243 [confirmed].[^1]\n\n[^1]: The archive.\n"
    assert rules(tmp_path, ok) == []
    assert rules(tmp_path, "It took 243 [likely].[^2]\n") == ["footnote"]
    assert rules(tmp_path, "Nothing here.\n\n[^3]: Unused.\n") == ["footnote"]


def test_other_labels_are_unknown_and_links_are_not_labels(tmp_path):
    assert "unknown" in rules(tmp_path, "60% crossed it [simulated].\n")
    assert rules(tmp_path, "See [the ledger](https://example.org/x) for more.\n") == []


def test_methods_marked_not_a_claim_and_headings_are_skipped(tmp_path):
    text = "## Step 2 of 3\n\nAn AUC of 0.5 is a coin flip. <!-- not a claim -->\n\n![Under 3%](c.svg)\n"
    assert rules(tmp_path, text) == []


def test_the_drafts_in_the_repo_pass():
    drafts = sorted((Path(__file__).parents[1] / "drafts").glob("*.md"))
    assert drafts
    assert [str(p) for d in drafts for p in cc.check(d)] == []


def test_findings_mode_wants_a_label_on_bold_figures_only(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("**About 7% of people lost radar.**\n\n"
                      "**Planted:** 40 fields in the method.\n\n"
                      "- **Item 18.** Count the scenes.\n\n"
                      "**Nine in ten cities kept it, 90%.** [confirmed in two archives]\n", encoding="utf-8")
    problems = cc.check_findings(readme)
    assert [p.rule for p in problems] == ["finding"] and problems[0].line == 1


def test_findings_mode_catches_a_bold_sentence_opening_a_list_item(tmp_path):
    path = tmp_path / "README.md"
    path.write_text("Intro.\n\n- **Sudan's worst quarter left 91% of its land dark.** More text.\n", encoding="utf-8")
    assert [p.rule for p in cc.check_findings(path)] == ["finding"]
    # a short name for the item is not a finding
    path.write_text("Intro.\n\n- **Libya (2024 Q3):** text.\n- **Option 2** - text.\n", encoding="utf-8")
    assert cc.check_findings(path) == []
