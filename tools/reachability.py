"""Merge the reachability logs kept in research notes into one table per host.

    python tools/reachability.py research/reading-list/*.md --out research/reading-list/reachability.csv

Research notes in this repository end with a `## Reachability log`: a Markdown table
whose rows are `| UTC time | web address | result |`, written when someone actually
tried to fetch the address while working. This tool reads those tables (it makes no
network requests of its own) and writes one row per host:

    host, verdict, tries, last_checked, example_url, evidence

`verdict` is

- `open` when any try got a 2xx or 3xx answer;
- `blocked` when the network in between refused (a proxy 403, "blocked");
- `login` when the host answered but asked for a key or login (401, "token");
- `flaky` when the only failures were resets or timeouts;
- `unclear` otherwise.

A host is `open` if any try got through, so one good answer outweighs an earlier
failure; `evidence` keeps the other results so nothing is hidden. The verdicts describe
the machine and day the logs were written on, not the host for everyone.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

ROW = re.compile(r"^\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*(.*?)\s*\|\s*$")
URL = re.compile(r"https?://[^\s|)]+")
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")
COLUMNS = ["host", "verdict", "tries", "last_checked", "example_url", "evidence"]
RANK = {"open": 0, "login": 1, "flaky": 2, "blocked": 3, "unclear": 4}


def log_rows(text: str) -> list[tuple[str, str, str]]:
    """(time, url, result) for each row of every `## Reachability log` table."""
    rows: list[tuple[str, str, str]] = []
    inside = False
    day = ""  # a table may give the day once, in its header: "| UTC time (2026-12-17) |"
    for line in text.splitlines():
        if line.startswith("## "):
            inside = line.strip().lower().startswith("## reachability log")
            day = ""
            continue
        if not inside:
            continue
        match = ROW.match(line)
        if not match:
            continue
        when, where, result = match.groups()
        found = URL.search(where)
        if not found:
            header_day = DAY.search(when)
            if header_day:
                day = header_day.group(0)
            continue
        if set(when) <= set("-: "):
            continue
        if not DAY.search(when) and day:
            when = f"{day} {when}"
        rows.append((stamp(when), found.group(0), result))
    return rows


def stamp(when: str) -> str:
    """Write '2026-12-17 20:59:48', '2026-12-17T20:59Z' and the like one way, so they sort."""
    match = re.match(r"(\d{4}-\d{2}-\d{2})[T ]?(\d{1,2}:\d{2}(:\d{2})?)?", when.strip())
    if not match:
        return when
    day, clock = match.group(1), match.group(2) or "00:00"
    if clock.count(":") == 1:
        clock += ":00"
    return f"{day}T{clock.zfill(8)}Z"


def verdict(result: str) -> str:
    text = re.sub(r"not (a )?proxy( 403)?", "", result.lower())
    if re.match(r"^(http )?[23]\d\d\b", text):
        return "open"
    if "blocked" in text or "proxy" in text or "connect 403" in text:
        return "blocked"
    if re.match(r"^(http )?401\b", text) or "token" in text:
        return "login"
    if "reset" in text or "timeout" in text or "timed out" in text:
        return "flaky"
    return "unclear"


def merge(rows: list[tuple[str, str, str]]) -> list[dict[str, str]]:
    by_host: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for when, url, result in rows:
        host = (urlparse(url).hostname or "").lower()
        if host:
            by_host[host].append((when, url, result))
    table = []
    for host, tries in sorted(by_host.items()):
        verdicts = [verdict(r) for _, _, r in tries]
        best = min(verdicts, key=RANK.__getitem__)
        chosen = tries[verdicts.index(best)]
        others = sorted({r for (_, _, r), v in zip(tries, verdicts) if v != best})
        table.append({
            "host": host,
            "verdict": best,
            "tries": str(len(tries)),
            "last_checked": max(w for w, _, _ in tries),
            "example_url": chosen[1],
            "evidence": "; ".join([chosen[2], *others])[:300],
        })
    return table


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("notes", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, help="CSV to write (default: print to stdout)")
    args = parser.parse_args(argv)
    rows = [row for path in args.notes for row in log_rows(path.read_text(encoding="utf-8"))]
    table = merge(rows)
    handle = args.out.open("w", newline="", encoding="utf-8") if args.out else sys.stdout
    writer = csv.DictWriter(handle, fieldnames=COLUMNS)
    writer.writeheader()
    writer.writerows(table)
    if args.out:
        handle.close()
    counts = defaultdict(int)
    for row in table:
        counts[row["verdict"]] += 1
    print(f"{len(rows)} tries, {len(table)} hosts: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())),
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
