"""Step 3 of a real run: score downloaded scenes against the published events.

For each event in the manifest, resample its pre-event and post-event scenes onto a
grid around its private footprint, compute the change map, and take the footprint
score. Per-event scores go to a private file under local/. The only thing printed
is the aggregate summary from ``validate.public_summary``.

    python sudan_radar/scripts/score_run.py \
        --events sudan_radar/data/events_yale_hrl_2024.csv sudan_radar/local/controls.csv \
        --aois sudan_radar/local/aois.geojson \
        --manifest sudan_radar/local/manifest_s1_backscatter.json \
        --signal backscatter --reader geotiff --sensor "Sentinel-1 RTC (C-band)" \
        --threshold 3.0 --out sudan_radar/local/results/scores_s1_backscatter.json

The manifest is a local JSON object keyed by event id:
``{"yhrl24-01": {"pre": ["...tif", "..."], "post": ["...tif", "..."]}}``.
For ``--signal coherence`` list coherence rasters: pairs wholly before the event
window under "pre", pairs spanning or after it under "post".

The threshold only sets the detection and false alarm rates; AUC does not depend on
it. Choose it before looking at results, and report it.

``--background ring`` is the exploratory score from amendment 1 of
docs/preregistration.md: the footprint score minus the median change in a band of
land around the village. The pre-registered hypotheses use ``--background none``.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sudan_radar.change import (  # noqa: E402
    amplitude_change,
    background_corrected_score,
    coherence_drop,
    footprint_score,
)
from sudan_radar.events import load_events, load_local_aois  # noqa: E402
from sudan_radar.validate import evaluate_by_season, public_summary  # noqa: E402

SIGNALS = {"backscatter": amplitude_change, "coherence": coherence_drop}


BACKGROUNDS = ("none", "ring")


def score_event(
    entry: dict, geometry: dict, *, signal: str, reader, pixel_size: float, background: str = "none"
) -> float:
    from sudan_radar.loaders import build_stack, footprint_mask, grid_for, ring_mask

    grid = grid_for(geometry, pixel_size=pixel_size)
    pre = build_stack(entry["pre"], grid, reader)
    post = build_stack(entry["post"], grid, reader)
    change_map = SIGNALS[signal](pre, post)
    mask = footprint_mask(geometry, grid)
    if background == "ring":
        return background_corrected_score(change_map, mask, ring_mask(mask, grid))
    return footprint_score(change_map, mask)


def main(argv: list[str] | None = None) -> int:
    from sudan_radar.loaders import READERS

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--events", type=Path, nargs="+", required=True)
    parser.add_argument("--aois", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--signal", choices=sorted(SIGNALS), required=True)
    parser.add_argument("--reader", choices=sorted(READERS), required=True)
    parser.add_argument("--sensor", required=True, help="label for the summary, e.g. 'Sentinel-1 RTC (C-band)'")
    parser.add_argument("--threshold", type=float, required=True)
    parser.add_argument("--pixel-size", type=float, default=10.0)
    parser.add_argument("--min-group", type=int, default=5)
    parser.add_argument(
        "--background", choices=BACKGROUNDS, default="none",
        help="'ring' subtracts the change around the village (exploratory, amendment 1)",
    )
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)

    for name, path in (("--manifest", args.manifest), ("--out", args.out)):
        if "local" not in path.resolve().parts:
            parser.error(f"{name} must point into a local/ folder, since it is per site")

    events = [event for path in args.events for event in load_events(path)]
    aois = load_local_aois(args.aois)
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    reader = READERS[args.reader]

    scores: dict[str, float] = {}
    problems: dict[str, str] = {}
    for event in events:
        entry = manifest.get(event.event_id)
        geometry = aois.get(event.event_id)
        if entry is None or geometry is None:
            continue
        try:
            scores[event.event_id] = score_event(
                entry, geometry, signal=args.signal, reader=reader, pixel_size=args.pixel_size,
                background=args.background,
            )
        except (ValueError, KeyError, OSError) as error:
            problems[event.event_id] = f"{type(error).__name__}: {error}"

    args.out.parent.mkdir(parents=True, exist_ok=True)
    private = {
        "signal": args.signal,
        "reader": args.reader,
        "sensor": args.sensor,
        "threshold": args.threshold,
        "background": args.background,
        "scores": {key: (None if math.isnan(value) else value) for key, value in scores.items()},
        "problems": problems,
    }
    args.out.write_text(json.dumps(private, indent=2), encoding="utf-8")

    results = evaluate_by_season(events, scores, threshold=args.threshold)
    summary = public_summary(results, sensor=f"{args.sensor}, {args.signal}", min_group=args.min_group)
    summary["threshold"] = args.threshold
    summary["background"] = args.background
    summary["events_scored"] = sum(not math.isnan(value) for value in scores.values())
    summary["events_failed"] = len(problems)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
