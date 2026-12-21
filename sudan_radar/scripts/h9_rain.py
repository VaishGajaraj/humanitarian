"""Amendment 9, H9: was the ground wetter at one year's radar scenes than the other's?

For every site-year in the radar manifest, reads CHIRPS v3 pentad rain at the site's
point for each scene (the pentad holding the scene date plus the one before), and writes
the mean over after-scenes minus the mean over before-scenes to a JSON under local/.
Then scores H9 the same way as H7a: AUC on the half of pairs best matched on that change.
Prints aggregates only.

    python sudan_radar/scripts/h9_rain.py --manifest sudan_radar/local/manifest_s1_vv.json \\
        --aois sudan_radar/local/aois.geojson --scores sudan_radar/local/results/vv_2021.json \\
        --out sudan_radar/local/h9/rain.json [--second pl20] [--drop 28 29 34]
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import h7a_ndvi  # noqa: E402
import h7a_score  # noqa: E402
from sudan_radar.events import load_local_aois  # noqa: E402

DATE = re.compile(r"_(\d{8})T\d{6}_")


def scene_date(path: str) -> date:
    m = DATE.search(Path(path).name)
    if not m:
        raise ValueError(f"no acquisition date in {Path(path).name}")
    s = m.group(1)
    return date(int(s[:4]), int(s[4:6]), int(s[6:]))


def wetness_change(manifest: dict, rain_at: dict) -> dict[str, float]:
    """{event_id: mean rain over after-scenes minus mean over before-scenes}.

    ``rain_at[(event_id, pentad)]`` is millimetres; a scene counts its own pentad plus the
    one before."""
    from hcommon.chirps_pentad import pentad_of, previous_pentad

    out = {}
    for eid, entry in manifest.items():
        sides = {}
        for side in ("pre", "post"):
            vals = []
            for path in entry[side]:
                k = pentad_of(scene_date(path))
                vals.append(rain_at[(eid, k)] + rain_at[(eid, previous_pentad(k))])
            sides[side] = sum(vals) / len(vals) if vals else math.nan
        out[eid] = sides["post"] - sides["pre"]
    return out


def fetch_rain(manifest: dict, aois: dict, partial: Path, threads: int = 1) -> dict:
    from hcommon.chirps_pentad import pentad_of, previous_pentad, read_points

    need: dict[tuple, list[str]] = defaultdict(list)
    for eid, entry in manifest.items():
        for side in ("pre", "post"):
            for path in entry[side]:
                k = pentad_of(scene_date(path))
                for key in (k, previous_pentad(k)):
                    if eid not in need[key]:
                        need[key].append(eid)
    centres = {eid: h7a_ndvi.centre(aois[eid]) for eid in manifest}

    def one(key):
        ids = need[key]
        try:
            return key, dict(zip(ids, read_points(key, [centres[i] for i in ids], cache_dir=partial.parent / "chirps_cache")))
        except RuntimeError as err:  # the server drops connections; skip and try on the next run
            print(f"skipped {key}: {str(err)[-80:]}", flush=True)
            return key, None

    # Pentads already read are kept in ``partial`` so a dropped connection costs one file.
    done = {tuple(json.loads(k)): v for k, v in (json.loads(partial.read_text()).items() if partial.exists() else [])}
    todo = [k for k in sorted(need) if k not in done]
    with ThreadPoolExecutor(threads) as pool:
        for n, (key, vals) in enumerate(pool.map(one, todo), 1):
            if vals is None:
                continue
            done[key] = vals
            partial.write_text(json.dumps({json.dumps(list(k)): v for k, v in done.items()}))
            if n % 20 == 0:
                print(f"{n} of {len(todo)} pentad files read", flush=True)
    missing = [k for k in need if k not in done]
    if missing:
        raise SystemExit(f"{len(missing)} of {len(need)} pentad files still unread; run again to fetch them")
    return {(eid, key): v for key, vals in done.items() for eid, v in vals.items()}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--aois", type=Path, required=True)
    p.add_argument("--scores", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--first", default="yhrl24")
    p.add_argument("--second", default="pl21")
    p.add_argument("--drop", nargs="*", default=[])
    a = p.parse_args(argv)
    for path in (a.manifest, a.out):
        if "local" not in path.resolve().parts:
            p.error(f"{path} must be under a local/ folder")
    manifest = json.loads(a.manifest.read_text())
    a.out.parent.mkdir(parents=True, exist_ok=True)
    if a.out.exists():
        change = json.loads(a.out.read_text())
    else:
        rain_at = fetch_rain(manifest, load_local_aois(a.aois), a.out.with_name("rain_by_pentad.json"))
        change = wetness_change(manifest, rain_at)
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps(change))

    # Reuse H7a's pairing, matching and bootstrap with wetness in place of vegetation.
    as_windows = {}
    for eid, v in change.items():
        as_windows[f"{eid}|pre"] = {"ndvi": 0.0}
        as_windows[f"{eid}|post"] = {"ndvi": v}
    scores = h7a_score.flatten_scores(json.loads(a.scores.read_text()))
    pairs, missing = h7a_score.build_pairs(scores, as_windows, a.first, a.second, set(a.drop))
    out = {"pairs_scored": len(pairs), "left_out": missing}
    if len(pairs) < 30:
        out["verdict"] = "stop: fewer than 30 scored pairs"
        print(json.dumps(out, indent=1))
        return 0
    half = h7a_score.matched_half(pairs)
    auc = h7a_score.auc_of(half)
    lo, hi = h7a_score.bootstrap(half)
    out.update({
        "mean_wetness_change_mm_burned": round(sum(q["burned_vc"] for q in pairs) / len(pairs), 1),
        "mean_wetness_change_mm_control": round(sum(q["control_vc"] for q in pairs) / len(pairs), 1),
        "share_pairs_control_wetter_change": round(sum(q["control_vc"] > q["burned_vc"] for q in pairs) / len(pairs), 3),
        "auc_all_pairs": round(h7a_score.auc_of(pairs), 3),
        "matched_half": len(half),
        "largest_gap_kept_mm": round(abs(half[-1]["burned_vc"] - half[-1]["control_vc"]), 1),
        "auc_matched_half": round(auc, 3),
        "interval_95": [round(lo, 3), round(hi, 3)],
        "verdict": "pass" if auc >= h7a_score.PASS_AUC and lo > h7a_score.PASS_LOWER else "fail",
    })
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
