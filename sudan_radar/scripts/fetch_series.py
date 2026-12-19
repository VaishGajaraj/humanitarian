"""Amendment 5: fetch a dry-months series of Sentinel-1 RTC scenes for each site.

For each event with a private footprint, this takes one track, merges frames of the
same day, and keeps the last ``--before`` dates before the event's window starts plus
every date from the window start to ``--series-end`` (month-day, in the event's own
year). Clipped rasters and a manifest go under local/. Scenes already on disk are
reused. The only thing printed is a count of usable sites and median series lengths.

    python sudan_radar/scripts/fetch_series.py \\
        --events sudan_radar/data/events_yale_hrl_2024.csv \\
                 sudan_radar/data/controls_placebo_2021.csv \\
                 sudan_radar/data/controls_placebo_2020.csv \\
        --aois sudan_radar/local/aois.geojson --relative-orbit 138 \\
        --scenes sudan_radar/local/scenes_s1 \\
        --manifest sudan_radar/local/manifest_series_vv.json

Then score with ``score_series.py``.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fetch_pc_rtc import PRE_DAYS, _one_per_day, _search_box, _write  # noqa: E402
from sudan_radar.events import load_events, load_local_aois  # noqa: E402
from sudan_radar.guardrails import assert_public_safe  # noqa: E402
from sudan_radar.loaders import grid_for, read_geotiff  # noqa: E402
from sudan_radar.pc_rtc import fetch_token, search_rtc, sign  # noqa: E402
from sudan_radar.series import select_series  # noqa: E402


def _month_day(text: str) -> tuple[int, int]:
    month, _, day = text.partition("-")
    date(2000, int(month), int(day))  # validates
    return int(month), int(day)


def main(argv: list[str] | None = None, *, search=search_rtc, token=fetch_token, read=read_geotiff, write=_write) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--events", type=Path, nargs="+", required=True)
    parser.add_argument("--aois", type=Path, required=True)
    parser.add_argument("--polarization", default="vv", choices=["vv", "vh"])
    parser.add_argument("--relative-orbit", type=int, required=True)
    parser.add_argument("--before", type=int, default=4, help="dates kept before the window starts")
    parser.add_argument("--series-end", type=_month_day, default=(5, 31), help="last month-day kept, e.g. 05-31")
    parser.add_argument("--pixel-size", type=float, default=10.0)
    parser.add_argument("--scenes", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args(argv)

    for name, path in (("--scenes", args.scenes), ("--manifest", args.manifest)):
        if "local" not in path.resolve().parts:
            parser.error(f"{name} must point into a local/ folder, since it holds per-site data")

    events = [event for path in args.events for event in load_events(path)]
    aois = load_local_aois(args.aois)
    manifest: dict[str, dict] = {}
    lengths: dict[str, list[tuple[int, int]]] = {}
    tested: dict[str, int] = {}
    for event in events:
        geometry = aois.get(event.event_id)
        if geometry is None:
            continue
        kind = event.kind.value
        tested[kind] = tested.get(kind, 0) + 1
        series_end = date(event.window_start.year, *args.series_end)
        scenes = search(_search_box(geometry), event.window_start - timedelta(days=PRE_DAYS), series_end)
        scenes = [scene for scene in scenes if scene.path == args.relative_orbit]
        scenes, frames = _one_per_day(scenes)
        chosen = [scenes[i] for i in select_series(
            [scene.acquired.date() for scene in scenes], event.window_start, series_end, before=args.before
        )]
        n_before = sum(scene.acquired.date() < event.window_start for scene in chosen)
        if n_before < 2 or len(chosen) - n_before < 2:
            # Say why, so a site does not drop out of the count unnoticed: a window that starts
            # after the series end (e.g. 26 May against 31 May) leaves no dates after it.
            why = ("its window starts after the series end" if event.window_start >= series_end
                   else f"{n_before} dates before and {len(chosen) - n_before} from the window")
            print(f"skipped {event.event_id}: {why}", file=sys.stderr)
            continue
        grid = grid_for(geometry, pixel_size=args.pixel_size)
        signed_token = None
        folder = args.scenes / event.event_id
        folder.mkdir(parents=True, exist_ok=True)
        files = []
        for scene in chosen:
            out = folder / f"{scene.scene_id}_{args.polarization}.tif"
            if not out.exists():
                signed_token = signed_token or token()
                layer = None
                for frame in frames[scene.scene_id]:
                    part = read(sign(frame.href(args.polarization), signed_token), grid)
                    layer = part if layer is None else np.where(np.isfinite(layer), layer, part)
                write(out, layer, grid)
            files.append(str(out))
        manifest[event.event_id] = {
            "dates": [scene.acquired.date().isoformat() for scene in chosen],
            "files": files,
            "n_before": n_before,
        }
        lengths.setdefault(kind, []).append((n_before, len(chosen) - n_before))

    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    summary = {
        "source": "Sentinel-1 RTC, Planetary Computer",
        "polarization": args.polarization,
        "relative_orbit": args.relative_orbit,
        "usable_sites": {kind: f"{len(lengths.get(kind, []))} of {count}" for kind, count in sorted(tested.items())},
        "median_dates_before_and_from_window": {
            kind: [statistics.median(b for b, _ in sizes), statistics.median(a for _, a in sizes)]
            for kind, sizes in sorted(lengths.items())
        },
    }
    assert_public_safe(summary)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
