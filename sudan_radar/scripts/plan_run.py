"""Step 1 of a real run: which published events can radar test at all?

For every event with a private footprint, find Sentinel-1 and NISAR scenes around
its damage window and check whether each track has at least two scenes before and
two after. Per-event plans (scene ids, tracks) go to a private file; the only thing
printed is an aggregate count per sensor and season.

    python sudan_radar/scripts/plan_run.py \
        --events sudan_radar/data/events_yale_hrl_2024.csv \
        --aois sudan_radar/local/aois.geojson \
        --out sudan_radar/local/results/plans.json

``aois.geojson`` is a FeatureCollection of settlement footprints with
``properties.event_id`` matching the event table. Build it locally from the
source reports; it must never be committed.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sudan_radar.events import load_events, load_local_aois  # noqa: E402
from sudan_radar.guardrails import assert_public_safe  # noqa: E402
from sudan_radar.search import PRODUCTS, find_scenes, geometry_to_wkt, plan_stacks  # noqa: E402

PRE_DAYS = 180  # how far back to look for a stable baseline


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--events", type=Path, nargs="+", required=True)
    parser.add_argument("--aois", type=Path, required=True)
    parser.add_argument("--products", nargs="+", default=["s1_grd", "nisar_gcov"], choices=sorted(PRODUCTS))
    parser.add_argument("--post-days", type=int, default=60)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)

    if "local" not in args.out.resolve().parts:
        parser.error("--out must point into a local/ folder, since plans name scenes per site")

    events = [event for path in args.events for event in load_events(path)]
    aois = load_local_aois(args.aois)
    missing = [event.event_id for event in events if event.event_id not in aois]

    plans: dict[str, dict] = {}
    usable = Counter()
    tested = Counter()
    for event in events:
        geometry = aois.get(event.event_id)
        if geometry is None:
            continue
        wkt = geometry_to_wkt(geometry)
        season = "rainy_season" if event.rainy_season else "dry_season"
        plans[event.event_id] = {}
        for product in args.products:
            scenes = find_scenes(
                product,
                wkt,
                event.window_start - timedelta(days=PRE_DAYS),
                event.window_end + timedelta(days=args.post_days),
            )
            stacks = plan_stacks(scenes, event.window_start, event.window_end, post_days=args.post_days)
            best = stacks[0] if stacks else None
            plans[event.event_id][product] = {
                "usable": bool(best and best.usable),
                "track": list(best.track) if best else None,
                "pre": [scene.scene_id for scene in best.pre] if best else [],
                "post": [scene.scene_id for scene in best.post] if best else [],
            }
            tested[(product, season)] += 1
            if best and best.usable:
                usable[(product, season)] += 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(plans, indent=2), encoding="utf-8")

    summary = {
        "events_in_tables": len(events),
        "events_without_footprint": len(missing),
        "usable_stacks": {
            f"{product}/{season}": f"{usable[(product, season)]} of {tested[(product, season)]}"
            for product, season in sorted(tested)
        },
    }
    assert_public_safe(summary)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
