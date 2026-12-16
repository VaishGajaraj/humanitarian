"""Exploratory paired check from amendment 3 of docs/preregistration.md.

Each burned site has itself in an earlier year as its control. This reads one or two
private score files written by ``score_run.py`` and prints only aggregates: how many
sites could be paired, the share whose first-group score is higher than their
second-group score, and a two-sided exact sign test. It does not judge any
hypothesis.

    python sudan_radar/scripts/paired_check.py \\
        --scores sudan_radar/local/results/vv_2021_none.json \\
        --first yhrl24 --second pl21

Ids are paired on the number after the dash (``yhrl24-07`` with ``pl21-07``). Pass a
second ``--scores`` file when the two groups were scored in separate runs.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from math import comb
from pathlib import Path


def paired_summary(first: dict[str, float | None], second: dict[str, float | None]) -> dict:
    """Pair two {number: score} maps and summarise. Pairs with a missing score are skipped."""

    higher = []
    for key, value in first.items():
        other = second.get(key)
        if value is None or other is None or math.isnan(value) or math.isnan(other) or value == other:
            continue
        higher.append(value > other)
    n, k = len(higher), sum(higher)
    if not n:
        return {"pairs": 0, "share_first_higher": None, "sign_test_p": None}
    tail = sum(comb(n, i) for i in range(max(k, n - k), n + 1)) / 2**n
    return {"pairs": n, "share_first_higher": round(k / n, 3), "sign_test_p": round(min(1.0, 2 * tail), 4)}


def _by_number(scores: dict, prefix: str) -> dict[str, float | None]:
    return {key.split("-", 1)[1]: value for key, value in scores.items() if key.startswith(prefix + "-")}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scores", type=Path, nargs="+", required=True)
    parser.add_argument("--first", required=True, help="id prefix of the first group, e.g. yhrl24")
    parser.add_argument("--second", required=True, help="id prefix of the second group, e.g. pl21")
    args = parser.parse_args(argv)
    for path in args.scores:
        if "local" not in path.resolve().parts:
            parser.error("score files hold per-site results and must be under a local/ folder")
    merged: dict = {}
    for path in args.scores:
        merged.update(json.loads(path.read_text(encoding="utf-8"))["scores"])
    summary = paired_summary(_by_number(merged, args.first), _by_number(merged, args.second))
    summary.update({"first": args.first, "second": args.second})
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
