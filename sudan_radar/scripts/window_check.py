"""Check whether burned rows with their own date windows change the AUC.

Placebo controls copy the standard window (31 Mar to 12 Jun) into an earlier year.
A burned row whose window differs from that standard is compared against a control
from another season. This script handles both halves of the check:

1. ``matched``: write a control table, into a ``local/`` folder, in which each such
   control row takes its burned row's window moved back by the same number of years.
   Fetch and score it with ``fetch_pc_rtc.py`` and ``score_run.py`` as usual.

       python sudan_radar/scripts/window_check.py matched \\
           --burned sudan_radar/data/events_yale_hrl_2024.csv \\
           --controls sudan_radar/data/controls_placebo_2021.csv \\
           --out sudan_radar/local/matched/pl21_all.csv

2. ``auc``: read private score files from ``score_run.py`` and print only aggregates:
   the AUC as scored, without the mismatched pairs, and (with ``--matched-scores``)
   with matched windows, each with a bootstrap interval.

       python sudan_radar/scripts/window_check.py auc \\
           --burned sudan_radar/data/events_yale_hrl_2024.csv \\
           --controls sudan_radar/data/controls_placebo_2021.csv \\
           --scores sudan_radar/local/results/scores_s1_vv_2021.json \\
           --matched-scores sudan_radar/local/results/scores_s1_vv_2021_matched.json

Ids pair on the number after the dash (``yhrl24-28`` with ``pl21-28``).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sudan_radar.validate import auc_interval, roc_auc  # noqa: E402


def number(event_id: str) -> str:
    return event_id.rsplit("-", 1)[-1]


def _rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _move_back(day: str, years: int) -> str:
    parsed = date.fromisoformat(day)
    try:
        return parsed.replace(year=parsed.year - years).isoformat()
    except ValueError:  # 29 February into a non-leap year
        return parsed.replace(year=parsed.year - years, day=28).isoformat()


def mismatched(burned: list[dict], controls: list[dict]) -> dict[str, tuple[dict, dict]]:
    """Pairs whose control window is not the burned window moved back whole years."""

    by_number = {number(row["event_id"]): row for row in burned}
    out = {}
    for control in controls:
        key = number(control["event_id"])
        source = by_number.get(key)
        if source is None:
            continue
        years = date.fromisoformat(source["window_end"]).year - date.fromisoformat(control["window_end"]).year
        if (
            _move_back(source["window_start"], years) != control["window_start"]
            or _move_back(source["window_end"], years) != control["window_end"]
        ):
            out[key] = (source, control)
    return out


def matched_controls(burned: list[dict], controls: list[dict]) -> list[dict]:
    """The control table with each mismatched row given its burned row's window."""

    fixes = mismatched(burned, controls)
    out = []
    for control in controls:
        key = number(control["event_id"])
        if key in fixes:
            source, _ = fixes[key]
            years = date.fromisoformat(source["window_end"]).year - date.fromisoformat(control["window_end"]).year
            control = dict(control)
            control["window_start"] = _move_back(source["window_start"], years)
            control["window_end"] = _move_back(source["window_end"], years)
        out.append(control)
    return out


def _scores(path: Path) -> dict[str, float]:
    raw = json.loads(path.read_text(encoding="utf-8"))["scores"]
    return {key: value for key, value in raw.items() if value is not None and not math.isnan(value)}


def _summary(positive: list[float], negative: list[float]) -> dict:
    low, high = auc_interval(positive, negative)
    return {"burned": len(positive), "control": len(negative), "auc": round(roc_auc(positive, negative), 3),
            "interval_95": [round(low, 3), round(high, 3)]}


def auc_variants(scores: dict[str, float], burned_prefix: str, control_prefix: str, drop: set[str],
                 matched: dict[str, float] | None = None) -> dict:
    def split(source: dict[str, float], skip: set[str]) -> tuple[list[float], list[float]]:
        pos = [v for k, v in source.items() if k.startswith(burned_prefix + "-") and number(k) not in skip]
        neg = [v for k, v in source.items() if k.startswith(control_prefix + "-") and number(k) not in skip]
        return pos, neg

    out = {
        "mismatched_pairs": len(drop),
        "mismatched_scored": sum(f"{burned_prefix}-{key}" in scores for key in drop),
        "as_scored": _summary(*split(scores, set())),
        "without_mismatched": _summary(*split(scores, drop)),
    }
    if matched is not None:
        out["matched_windows"] = _summary(*split(matched, set()))
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="mode", required=True)
    for name in ("matched", "auc"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--burned", type=Path, required=True)
        cmd.add_argument("--controls", type=Path, required=True)
    sub.choices["matched"].add_argument("--out", type=Path, required=True)
    sub.choices["auc"].add_argument("--scores", type=Path, required=True)
    sub.choices["auc"].add_argument("--matched-scores", type=Path)
    args = parser.parse_args(argv)

    burned, controls = _rows(args.burned), _rows(args.controls)
    if args.mode == "matched":
        if "local" not in args.out.resolve().parts:
            parser.error("--out must point into a local/ folder")
        rows = matched_controls(burned, controls)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(controls[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(json.dumps({"rows": len(rows), "windows_changed": len(mismatched(burned, controls))}))
        return 0

    drop = set(mismatched(burned, controls))
    burned_prefix = burned[0]["event_id"].rsplit("-", 1)[0]
    control_prefix = controls[0]["event_id"].rsplit("-", 1)[0]
    matched = _scores(args.matched_scores) if args.matched_scores else None
    print(json.dumps(auc_variants(_scores(args.scores), burned_prefix, control_prefix, drop, matched), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
