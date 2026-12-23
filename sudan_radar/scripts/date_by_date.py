"""What each radar date looked like, and how much the AUC depends on which dates are used.

The change score compares the mean of all "before" images with the mean of all "after"
images. If the ground first gets darker and then much brighter inside the "after" stack,
the two cancel and the score reads "little change". This script looks inside the stack:

* per date after the window: the median change in the village disc and in the land around
  it (the ring of ``loaders.ring_mask``), against that site's own January to March images;
* the AUC of the change score when only "after" images up to each cut-off date are used.

Exploratory: written on 23 December 2026, after the results it explains. It judges no
hypothesis. Prints medians, counts and AUCs over all sites only.

    python sudan_radar/scripts/date_by_date.py --manifest sudan_radar/local/manifest_s1_vv.json \\
        --aois sudan_radar/local/aois.geojson
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
import warnings
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from h9_rain import scene_date  # noqa: E402
from sudan_radar.change import footprint_score, to_db, welch_t  # noqa: E402
from sudan_radar.events import load_local_aois  # noqa: E402
from sudan_radar.validate import roc_auc  # noqa: E402

GROUPS = ("yhrl24", "pl21", "pl20")
CUTS = ((7, 10), (7, 24), (8, 5), (8, 31))


def site_series(entry: dict, geometry: dict, pixel_size: float = 10.0) -> dict:
    """{"pre"/"post": [(date, layer in dB)]} for one site, plus its village and ring masks."""
    from sudan_radar.loaders import footprint_mask, grid_for, read_geotiff, ring_mask

    grid = grid_for(geometry, pixel_size=pixel_size)
    village = footprint_mask(geometry, grid)
    out = {side: [(scene_date(p), to_db(read_geotiff(Path(p), grid))) for p in entry[side]] for side in ("pre", "post")}
    return {**out, "village": village, "ring": ring_mask(village, grid)}


def change_by_date(site: dict) -> dict[date, tuple[float, float]]:
    """{after-date: (village, ring) median dB minus the same place's January to March mean}."""
    dry = [layer for day, layer in site["pre"] if day.month in (1, 2, 3)]
    if not dry:
        return {}
    base = [np.nanmean([np.nanmedian(layer[site[m]]) for layer in dry]) for m in ("village", "ring")]
    return {day: tuple(float(np.nanmedian(layer[site[m]]) - b) for m, b in zip(("village", "ring"), base))
            for day, layer in site["post"]}


def score_up_to(site: dict, cut: tuple[int, int]) -> float:
    """The pre-registered change score, with only after-images up to (month, day) ``cut``."""
    post = [layer for day, layer in site["post"] if (day.month, day.day) <= cut]
    if len(site["pre"]) < 2 or len(post) < 2:
        return float("nan")
    pre = np.stack([layer for _, layer in site["pre"]])
    return footprint_score(np.abs(welch_t(pre, np.stack(post))), site["village"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--aois", type=Path, required=True)
    args = parser.parse_args(argv)
    if "local" not in args.manifest.resolve().parts:
        parser.error("--manifest must be under a local/ folder")
    warnings.simplefilter("ignore", RuntimeWarning)  # all-NaN pixels at a frame's edge
    manifest, aois = json.loads(args.manifest.read_text()), load_local_aois(args.aois)

    scores: dict[tuple, list[float]] = {}
    by_date: dict[str, dict[date, list]] = {g: {} for g in GROUPS}
    for event_id, entry in manifest.items():
        group = event_id.rsplit("-", 1)[0]
        site = site_series(entry, aois[event_id])
        for day, pair in change_by_date(site).items():
            if np.isfinite(pair).all():
                by_date[group].setdefault(day, []).append(pair)
        for cut in CUTS:
            value = score_up_to(site, cut)
            if np.isfinite(value):
                scores.setdefault((group, cut), []).append(value)

    for group in GROUPS:
        for day, pairs in sorted(by_date[group].items()):
            if len(pairs) >= 20:
                village, ring = (statistics.median(p[i] for p in pairs) for i in (0, 1))
                print(f"{group} {day}: village {village:+.1f} dB, land around {ring:+.1f} dB ({len(pairs)} sites)")
    for cut in CUTS:
        line = [f"{a} against {b} {roc_auc(scores[(a, cut)], scores[(b, cut)]):.2f}"
                for a, b in (("yhrl24", "pl21"), ("yhrl24", "pl20"), ("pl21", "pl20"))
                if scores.get((a, cut)) and scores.get((b, cut))]
        print(f"after-images up to {date(2000, *cut):%-d %B}: " + "; ".join(line))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
