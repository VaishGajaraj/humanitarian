"""Step 2 of a real run, Sentinel-1 only: fetch RTC backscatter from Planetary Computer.

No account is needed. For every event with a private footprint, this finds Sentinel-1
RTC scenes around its damage window, picks the track with the most scenes before and
after (at least two of each), reads only the part of each scene around the
settlement, and writes those small rasters and a manifest for ``score_run.py``. All
output goes under local/. The only thing printed is a count of usable events by
season.

    python sudan_radar/scripts/fetch_pc_rtc.py \
        --events sudan_radar/data/events_yale_hrl_2024.csv sudan_radar/local/controls.csv \
        --aois sudan_radar/local/aois.geojson \
        --scenes sudan_radar/local/scenes_s1 \
        --manifest sudan_radar/local/manifest_s1_backscatter.json

Then score with ``--reader geotiff --signal backscatter``.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sudan_radar.events import load_events, load_local_aois  # noqa: E402
from sudan_radar.guardrails import assert_public_safe  # noqa: E402
from sudan_radar.loaders import Grid, grid_for, read_geotiff  # noqa: E402
from sudan_radar.pc_rtc import fetch_token, search_rtc, sign  # noqa: E402
from sudan_radar.search import plan_stacks  # noqa: E402

PRE_DAYS = 180  # as in plan_run.py and the pre-registration
SEARCH_MARGIN_DEG = 0.01  # about 1 km: the box sent to the catalogue, not the footprint


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--events", type=Path, nargs="+", required=True)
    parser.add_argument("--aois", type=Path, required=True)
    parser.add_argument("--polarization", default="vv", choices=["vv", "vh"])
    parser.add_argument("--post-days", type=int, default=60)
    parser.add_argument("--pixel-size", type=float, default=10.0)
    parser.add_argument(
        "--relative-orbit", type=int, default=None,
        help="use only this Sentinel-1 track, so every site is seen from the same geometry (amendment 3)",
    )
    parser.add_argument("--scenes", type=Path, required=True, help="folder under local/ for the clipped rasters")
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args(argv)

    for name, path in (("--scenes", args.scenes), ("--manifest", args.manifest)):
        if "local" not in path.resolve().parts:
            parser.error(f"{name} must point into a local/ folder, since it holds per-site data")

    events = [event for path in args.events for event in load_events(path)]
    aois = load_local_aois(args.aois)

    manifest: dict[str, dict] = {}
    tested, usable = Counter(), Counter()
    stack_sizes: dict[str, list[tuple[int, int]]] = {}
    for event in events:
        geometry = aois.get(event.event_id)
        if geometry is None:
            continue
        season = "rainy_season" if event.rainy_season else "dry_season"
        tested[season] += 1
        scenes = search_rtc(
            _search_box(geometry),
            event.window_start - timedelta(days=PRE_DAYS),
            event.window_end + timedelta(days=args.post_days),
        )
        if args.relative_orbit is not None:
            scenes = [scene for scene in scenes if scene.path == args.relative_orbit]
        scenes, frames = _one_per_day(scenes)
        stacks = plan_stacks(scenes, event.window_start, event.window_end, post_days=args.post_days)
        if not stacks or not stacks[0].usable:
            continue
        best = stacks[0]
        grid = grid_for(geometry, pixel_size=args.pixel_size)
        token = fetch_token()  # tokens are short-lived, so one per event
        folder = args.scenes / event.event_id
        folder.mkdir(parents=True, exist_ok=True)
        entry = {"pre": [], "post": []}
        for side, chosen in (("pre", best.pre), ("post", best.post)):
            for scene in chosen:
                out = folder / f"{scene.scene_id}_{args.polarization}.tif"
                if not out.exists():
                    layer = None
                    for frame in frames[scene.scene_id]:
                        part = read_geotiff(sign(frame.href(args.polarization), token), grid)
                        layer = part if layer is None else np.where(np.isfinite(layer), layer, part)
                    _write(out, layer, grid)
                entry[side].append(str(out))
        manifest[event.event_id] = entry
        usable[season] += 1
        stack_sizes.setdefault(event.kind.value, []).append((len(best.pre), len(best.post)))

    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    summary = {
        "source": "Sentinel-1 RTC, Planetary Computer",
        "polarization": args.polarization,
        "relative_orbit": args.relative_orbit,
        "events_with_usable_stacks": {season: f"{usable[season]} of {tested[season]}" for season in sorted(tested)},
        "median_scenes_before_and_after": {
            kind: [_median([pre for pre, _ in sizes]), _median([post for _, post in sizes])]
            for kind, sizes in sorted(stack_sizes.items())
        },
    }
    assert_public_safe(summary)
    print(json.dumps(summary, indent=2))
    return 0


def _one_per_day(scenes):
    """Merge frames of one acquisition: same track, same day, adjacent slices.

    A site near a slice boundary can appear in two frames taken seconds apart. Counted
    as two scenes, they would double that date's weight in the before or after stack,
    so each (track, day) becomes one scene whose frames are mosaicked when read
    (amendment 4).
    """

    groups: dict = {}
    for scene in scenes:
        groups.setdefault((scene.track, scene.acquired.date()), []).append(scene)
    representatives = [members[0] for members in groups.values()]
    frames = {members[0].scene_id: members for members in groups.values()}
    return sorted(representatives, key=lambda scene: scene.acquired), frames


def _median(values: list[int]) -> float:
    ordered = sorted(values)
    middle = len(ordered) // 2
    return float(ordered[middle]) if len(ordered) % 2 else (ordered[middle - 1] + ordered[middle]) / 2


def _search_box(geometry: dict) -> tuple[float, float, float, float]:
    from sudan_radar.loaders import _points

    xs, ys = zip(*_points(geometry))
    m = SEARCH_MARGIN_DEG
    return min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m


def _write(path: Path, layer, grid: Grid) -> None:
    import rasterio
    from affine import Affine

    with rasterio.open(
        path, "w", driver="GTiff", height=grid.shape[0], width=grid.shape[1], count=1,
        dtype="float32", crs=grid.crs, transform=Affine(*grid.transform), nodata=float("nan"),
    ) as dst:
        dst.write(layer.astype("float32"), 1)


if __name__ == "__main__":
    sys.exit(main())
