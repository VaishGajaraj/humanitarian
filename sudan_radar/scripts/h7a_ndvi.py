"""Amendment 7, H7a: median Sentinel-2 NDVI in each site's disc, before and after its window.

For every event row it reads the median NDVI of clear pixels (scene classes 4 and 5) in
the disc around the footprint's centre, over the same before window (180 days before the
window starts) and after window (60 days after it ends) as the radar stacks, through
``hcommon.s2ndvi`` (Planetary Computer, anonymous). Per-site values go to a JSON file
under local/; nothing positional is printed, only how many sites have all four values.

    python sudan_radar/scripts/h7a_ndvi.py \\
        --events sudan_radar/data/events_yale_hrl_2024.csv sudan_radar/data/controls_placebo_2021.csv \\
        --aois sudan_radar/local/aois.geojson --out sudan_radar/local/h7a/ndvi.json
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sudan_radar.events import load_events, load_local_aois  # noqa: E402

PRE_DAYS = 180  # as fetch_pc_rtc.PRE_DAYS and the pre-registration
POST_DAYS = 60


def centre(geometry: dict) -> tuple[float, float]:
    """Mean of the outer ring's vertices (the closing point counted once)."""
    ring = geometry["coordinates"][0] if geometry["type"] == "Polygon" else geometry["coordinates"][0][0]
    pts = ring[:-1] if ring[0] == ring[-1] else ring
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


def windows(event) -> dict[str, tuple]:
    return {
        "pre": (event.window_start - timedelta(days=PRE_DAYS), event.window_start - timedelta(days=1)),
        "post": (event.window_end + timedelta(days=1), event.window_end + timedelta(days=POST_DAYS)),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--events", type=Path, nargs="+", required=True)
    parser.add_argument("--aois", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--radius-m", type=float, default=200.0)
    parser.add_argument("--threads", type=int, default=4)
    args = parser.parse_args(argv)
    from hcommon import s2ndvi  # the shared reader; imported here so the helpers above need no extra install

    if "local" not in args.out.resolve().parts:
        parser.error("--out must point into a local/ folder, since it holds per-site values")

    events = [e for path in args.events for e in load_events(path)]
    aois = load_local_aois(args.aois)
    done = json.loads(args.out.read_text()) if args.out.exists() else {}

    jobs = []
    for e in events:
        if e.event_id not in aois:
            continue
        lon, lat = centre(aois[e.event_id])
        for side, (start, end) in windows(e).items():
            key = f"{e.event_id}|{side}"
            if key not in done or done[key].get("failed"):
                jobs.append((key, lon, lat, start, end))

    def one(job):
        key, lon, lat, start, end = job
        for attempt in range(3):
            try:
                return key, s2ndvi.median_ndvi(lon, lat, start, end, radius_m=args.radius_m, threads=6)
            except Exception as err:  # noqa: BLE001 - retried, then recorded as missing
                last = repr(err)
        return key, {"ndvi": math.nan, "pixels": 0, "scenes": 0, "failed": -1, "error": last[:200]}

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(args.threads) as pool:
        for n, (key, res) in enumerate(pool.map(one, jobs), 1):
            done[key] = res
            if n % 10 == 0:
                args.out.write_text(json.dumps(done))
                print(f"{n} of {len(jobs)} windows read", flush=True)
    args.out.write_text(json.dumps(done))

    ids = sorted({k.split("|")[0] for k in done})
    complete = [i for i in ids if all(not math.isnan(done.get(f"{i}|{s}", {}).get("ndvi", math.nan)) for s in ("pre", "post"))]
    print(json.dumps({"event_rows": len(ids), "rows_with_both_windows": len(complete),
                      "scenes_failed": sum(max(v.get("failed", 0), 0) for v in done.values())}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
