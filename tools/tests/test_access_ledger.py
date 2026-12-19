"""access_ledger/scripts/ledger_tool.py: the rules on rows, and the shipped ledger passes them."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("ledger_tool", ROOT / "access_ledger" / "scripts" / "ledger_tool.py")
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)

GOOD = {"id": "1", "date": "2020", "actor": "An agency", "region": "Japan", "kind": "law", "what": "A rule.",
        "quote": '"a short quote"', "source": "https://example.org/rule", "label": "confirmed", "added": "2026-12-19"}


def test_a_good_row_passes():
    assert tool.problems([GOOD]) == []


def test_each_rule_catches_its_fault():
    bad = [dict(GOOD, id="2", label="probably"), dict(GOOD, id="3", region="Mars"), dict(GOOD, id="4", source="a book"),
           dict(GOOD, id="5", quote='"' + "word " * 30 + '"'), dict(GOOD, id="6", region="Israel and Gaza"),
           dict(GOOD, id="7", what="a | b"), dict(GOOD, id="1"), dict(GOOD, id="8", actor="")]
    found = "\n".join(tool.problems([GOOD] + bad))
    for words in ("label must start", "region 'Mars'", "no web address", "past 25 words", "Israel and Gaza",
                  "breaks the table", "id repeats", "empty actor"):
        assert words in found


def test_old_rows_on_israel_and_gaza_stay():
    assert tool.problems([dict(GOOD, region="Israel and Gaza", added="2026-12-16")]) == []


def test_render_replaces_only_the_table():
    text = f"intro\n{tool.START}\nold\n{tool.END}\noutro"
    out = tool.rendered(text, [GOOD])
    assert out.startswith("intro\n") and out.endswith("\noutro") and "| 1 | 2020 | An agency |" in out


def test_shipped_ledger_is_clean_and_rendered():
    rows = tool.read()
    assert tool.problems(rows) == []
    assert tool.rendered(tool.README.read_text(encoding="utf-8"), rows) == tool.README.read_text(encoding="utf-8")
