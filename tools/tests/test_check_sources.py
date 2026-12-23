"""Tests for tools/check_sources.py, on small hand-written reading lists."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_sources  # noqa: E402

GOOD = """# A topic

## Reading list

### A sub-heading

- **Author, A. (2025). A title.** Journal. https://example.org/paper (opened 2026-12-17; abstract)
  - Found: what the paper says.
  - Bears on us: confirms.
  - Label: confirmed (abstract)

- **Author, B. (2024). Another.** https://example.org/two (opened 2026-12-17; page)
  - Found (as read): a figure from the page.
  - Bears on us: context.
  - Label: likely (summary)

## Seen, not read

- **Not checked here.** https://example.org/unread
"""


def write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_good_list_passes(tmp_path):
    found, count = check_sources.problems([write(tmp_path, "a.md", GOOD)], [])
    assert found == []
    assert count == 2  # the "Seen, not read" bullet is outside the reading list


def test_missing_parts_are_named(tmp_path):
    bad = GOOD.replace("  - Bears on us: confirms.\n", "").replace("(opened 2026-12-17; page)", "")
    bad = bad.replace("Label: likely", "Label: probably")
    found, _ = check_sources.problems([write(tmp_path, "a.md", bad)], [])
    text = "\n".join(found)
    assert "no 'Bears on us:' line" in text
    assert "no '(opened YYYY-MM-DD' note" in text
    assert "no 'Label:' line" in text
    assert len(found) == 3


def test_entry_without_address(tmp_path):
    bad = GOOD.replace(" https://example.org/paper", "")
    found, _ = check_sources.problems([write(tmp_path, "a.md", bad)], [])
    assert any("no web address" in line for line in found)


def test_file_without_reading_list(tmp_path):
    found, count = check_sources.problems([write(tmp_path, "a.md", "# Nothing\n")], [])
    assert count == 0 and "no entries" in found[0]


def test_cited_addresses_must_be_logged(tmp_path):
    lists = [write(tmp_path, "a.md", GOOD)]
    essay = write(tmp_path, "essay.md",
                  "As [A](https://example.org/paper/) found, and [C](https://example.org/three).\n"
                  "Also https://EXAMPLE.org/two.\n")
    found, _ = check_sources.problems(lists, [essay])
    assert found == [f"{essay}:1: cites an address no reading list logged: https://example.org/three"]


def test_main_exit_code_counts_problems(tmp_path):
    bad = GOOD.replace("  - Found: what the paper says.\n", "")
    assert check_sources.main([str(write(tmp_path, "a.md", bad))]) == 1
    assert check_sources.main([str(write(tmp_path, "b.md", GOOD))]) == 0


def test_a_bullet_without_bold_words_is_not_folded_into_the_entry_above(tmp_path):
    text = GOOD.replace("## Seen, not read", "- Jones (2025) https://example.org/plain\n* **Star bullet.** https://example.org/star\n\n## Seen, not read")
    found, _ = check_sources.problems([write(tmp_path, "a.md", text)], [])
    assert any("must open with bold words" in f for f in found)
    # a star bullet with bold words is an entry, and is checked like any other
    assert any("Star bullet" in f and "Found:" in f for f in found)


def test_an_index_readme_logs_no_address(tmp_path):
    readme = write(tmp_path, "README.md", "Index. https://example.org/only-in-the-index\n")
    cited = write(tmp_path, "w.md", "See https://example.org/only-in-the-index.\n")
    found, _ = check_sources.problems([write(tmp_path, "a.md", GOOD), readme], [cited])
    assert any("only-in-the-index" in f for f in found)


def test_an_address_outside_an_entry_does_not_count_as_logged(tmp_path):
    listed = write(tmp_path, "a.md", GOOD)
    cites = write(tmp_path, "w.md", "It says so (https://example.org/unread).\n")
    found, _ = check_sources.problems([listed], [cites])
    assert len(found) == 1 and "no reading list logged" in found[0]


def test_impossible_or_future_days_and_empty_lists_are_problems(tmp_path):
    for day in ("2026-13-40", "2999-01-01"):
        found, _ = check_sources.problems([write(tmp_path, "a.md", GOOD.replace("2026-12-17; page", f"{day}; page"))], [])
        assert len(found) == 1 and "not a past day" in found[0]
    found, _ = check_sources.problems([write(tmp_path, "README.md", "# Index\n")], [])
    assert found == ["no reading-list entry in any of the files given"]
