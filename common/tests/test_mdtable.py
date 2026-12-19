# Made-up tables for the parser's own checks; no result is read here.
import pytest

from hcommon.mdtable import table_after

DOC = """# Report

## Other
| a | b |
|---|---|
| 1 | 2 |

## The numbers

Some words.

| Set | Count |
|---|---:|
| North, burned | 41 |
| North, shifted | 164 |

Text after.

## Later
| x |
|---|
| 9 |
"""


def test_reads_the_table_under_its_heading():
    assert table_after(DOC, "The numbers") == [{"Set": "North, burned", "Count": "41"},
                                                {"Set": "North, shifted", "Count": "164"}]


def test_missing_heading_or_table():
    with pytest.raises(KeyError):
        table_after(DOC, "Nowhere")
    with pytest.raises(KeyError):
        table_after("## Empty\n\nNo table.\n\n## Next\n| a |\n|---|\n| 1 |\n", "Empty")


def test_ragged_row_is_refused():
    with pytest.raises(ValueError):
        table_after("## T\n| a | b |\n|---|---|\n| 1 |\n", "T")
