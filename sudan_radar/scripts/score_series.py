"""Amendment 5: score each site's dry-months series and print only aggregates.

For every site in a manifest from ``fetch_series.py``, this computes, date by date, the
median backscatter (dB) inside the footprint minus the median in a ring 100 to 400 m
around it, then two scores:

* ``step`` (pre-registered for amendment 5): the largest |Welch t| over every cut of
  the series into before and after, with the cut inside the damage window and at
  least two dates on each side.
* ``shift`` (exploratory): the mean of the last two dates minus the mean of the dates
  before the window, signed.

Per-site scores go to a private file under local/. Printed: AUC and rates by season
group from ``validate.public_summary``, for each score.

    python sudan_radar/scripts/score_series.py \\
        --events sudan_radar/data/events_yale_hrl_2024.csv sudan_radar/data/controls_placebo_2021.csv \\
        --aois sudan_radar/local/aois.geojson \\
        --manifest sudan_radar/local/manifest_series_vv.json \\
        --out sudan_radar/local/results/series_vv_2021.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sudan_radar.events import load_events, load_local_aois  # noqa: E402
from sudan_radar.series import end_minus_start, local_contrast_db, max_split_t  # noqa: E402
from sudan_radar.validate import evaluate_by_season, public_summary  # noqa: E402


def contrast_series(entry: dict, geometry: dict, *, read, pixel_size: float) -> list[float]:
    from sudan_radar.loaders import footprint_mask, grid_for, ring_mask

    grid = grid_for(geometry, pixel_size=pixel_size)
    mask = footprint_mask(geometry, grid)
    ring = ring_mask(mask, grid)
    return [local_contrast_db(read(Path(path), grid), mask, ring) for path in entry["files"]]


def main(argv: list[str] | None = None, *, read=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--events", type=Path, nargs="+", required=True)
    parser.add_argument("--aois", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--sensor", default="Sentinel-1 RTC (C-band)")
    parser.add_argument("--threshold", type=float, default=3.0, help="only sets detection rates for 'step'")
    parser.add_argument("--pixel-size", type=float, default=10.0)
    parser.add_argument("--min-group", type=int, default=5)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)

    for name, path in (("--manifest", args.manifest), ("--out", args.out)):
        if "local" not in path.resolve().parts:
            parser.error(f"{name} must point into a local/ folder, since it is per site")
    if read is None:
        from sudan_radar.loaders import read_geotiff as read

    events = [event for path in args.events for event in load_events(path)]
    aois = load_local_aois(args.aois)
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))

    step: dict[str, float] = {}
    shift: dict[str, float] = {}
    problems: dict[str, str] = {}
    for event in events:
        entry, geometry = manifest.get(event.event_id), aois.get(event.event_id)
        if entry is None or geometry is None:
            continue
        try:
            values = contrast_series(entry, geometry, read=read, pixel_size=args.pixel_size)
        except (ValueError, KeyError, OSError) as error:
            problems[event.event_id] = f"{type(error).__name__}: {error}"
            continue
        dates = [date.fromisoformat(text) for text in entry["dates"]]
        step[event.event_id] = max_split_t(dates, values, event.window_start)
        shift[event.event_id] = end_minus_start(values, before=entry["n_before"])

    def clean(scores: dict[str, float]) -> dict[str, float | None]:
        return {key: (None if math.isnan(value) else value) for key, value in scores.items()}

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(
        {"score": "step", "scores": clean(step), "shift": clean(shift), "problems": problems}, indent=2
    ), encoding="utf-8")

    printed = {}
    for name, scores, threshold in (("step", step, args.threshold), ("shift", shift, 0.0)):
        results = evaluate_by_season(events, scores, threshold=threshold)
        summary = public_summary(results, sensor=f"{args.sensor}, {name}", min_group=args.min_group)
        summary["threshold"] = threshold
        summary["sites_scored"] = sum(not math.isnan(value) for value in scores.values())
        printed[name] = summary
    printed["sites_failed"] = len(problems)
    print(json.dumps(printed, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
