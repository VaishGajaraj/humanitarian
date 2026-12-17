"""Tests for tools/reachability.py, on small hand-written logs."""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import reachability  # noqa: E402

NOTE = """# Notes

## Reachability log

| UTC time | URL | result |
|---|---|---|
| 2026-12-17T20:59Z | https://open.example.org/catalog | 200 |
| 2026-12-17 21:01:05 | https://open.example.org/other | proxy 403 (blocked) |
| 2026-12-17T21:02Z | https://shut.example.org/ | blocked (proxy CONNECT 403) |
| 2026-12-17T21:03Z | https://key.example.org/api | 401 (reachable; token required) |
| 2026-12-17T21:04Z | https://slow.example.org/ | connection reset by peer (not a proxy 403) |

## After the log

| 2026-12-17 | https://ignored.example.org/ | 200 |
"""

SECOND = """## Reachability log

| UTC time (2026-12-18) | URL | result |
|---|---|---|
| 08:00 | https://shut.example.org/again | proxy 403 |
"""


def test_rows_only_from_the_log_section():
    rows = reachability.log_rows(NOTE)
    assert [url for _, url, _ in rows] == [
        "https://open.example.org/catalog", "https://open.example.org/other",
        "https://shut.example.org/", "https://key.example.org/api", "https://slow.example.org/"]
    assert rows[0][0] == "2026-12-17T20:59:00Z"
    assert rows[1][0] == "2026-12-17T21:01:05Z"


def test_day_from_header_is_applied():
    assert reachability.log_rows(SECOND)[0][0] == "2026-12-18T08:00:00Z"


def test_verdicts():
    assert reachability.verdict("200 (listing)") == "open"
    assert reachability.verdict("301 (redirect)") == "open"
    assert reachability.verdict("000, blocked by proxy") == "blocked"
    assert reachability.verdict("000, blocked (would also need a login)") == "blocked"
    assert reachability.verdict("401 (token required)") == "login"
    assert reachability.verdict("connection reset by peer (not a proxy 403)") == "flaky"
    assert reachability.verdict("403 (S3 refuses listing; not proxy)") == "unclear"


def test_merge_keeps_best_and_the_rest_as_evidence():
    table = {row["host"]: row for row in reachability.merge(
        reachability.log_rows(NOTE) + reachability.log_rows(SECOND))}
    assert table["open.example.org"]["verdict"] == "open"
    assert "proxy 403 (blocked)" in table["open.example.org"]["evidence"]
    assert table["shut.example.org"]["tries"] == "2"
    assert table["shut.example.org"]["last_checked"] == "2026-12-18T08:00:00Z"
    assert table["key.example.org"]["verdict"] == "login"
    assert table["slow.example.org"]["verdict"] == "flaky"


def test_main_writes_csv(tmp_path):
    note = tmp_path / "n.md"
    note.write_text(NOTE, encoding="utf-8")
    out = tmp_path / "r.csv"
    assert reachability.main([str(note), "--out", str(out)]) == 0
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    assert [r["host"] for r in rows] == sorted(r["host"] for r in rows)
    assert set(rows[0]) == set(reachability.COLUMNS)
