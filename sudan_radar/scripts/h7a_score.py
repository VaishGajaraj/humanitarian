"""Amendment 7, H7a: AUC on the half of site pairs best matched on vegetation change.

Reads the private radar scores (score_run.py --out) and the private NDVI values
(h7a_ndvi.py --out), pairs ``yhrl24-NN`` with ``pl21-NN``, and keeps the half of pairs
whose vegetation change (after minus before) differs least between the two years. Prints
the AUC on that half with a 2,000-resample bootstrap interval (seed 7) and the verdict
against the pre-registered mark. Prints aggregates only.

    python sudan_radar/scripts/h7a_score.py --scores sudan_radar/local/results/vv_2021.json \\
        --ndvi sudan_radar/local/h7a/ndvi.json [--drop 28 29 34]
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sudan_radar.validate import roc_auc  # noqa: E402

PASS_AUC, PASS_LOWER = 0.35, 0.21
SEED, RESAMPLES = 7, 2000


def veg_change(ndvi: dict, event_id: str) -> float:
    pre = ndvi.get(f"{event_id}|pre", {}).get("ndvi", math.nan)
    post = ndvi.get(f"{event_id}|post", {}).get("ndvi", math.nan)
    return post - pre


def matched_half(pairs: list[dict]) -> list[dict]:
    """Half of the pairs (rounded down) with the smallest |change difference|; ties to lower id."""
    ranked = sorted(pairs, key=lambda p: (abs(p["burned_vc"] - p["control_vc"]), p["n"]))
    return ranked[: len(ranked) // 2]


def auc_of(pairs: list[dict]) -> float:
    return roc_auc([p["burned_score"] for p in pairs], [p["control_score"] for p in pairs])


def bootstrap(pairs: list[dict], resamples: int = RESAMPLES, seed: int = SEED) -> tuple[float, float]:
    rng = random.Random(seed)
    vals = sorted(auc_of([rng.choice(pairs) for _ in pairs]) for _ in range(resamples))
    return vals[int(0.025 * resamples)], vals[int(0.975 * resamples) - 1]


def build_pairs(scores: dict, ndvi: dict, first: str, second: str, drop: set[str]) -> tuple[list[dict], dict]:
    pairs, missing = [], {"no radar score": 0, "no NDVI in a window": 0, "dropped": 0}
    for n in sorted({k.split("-")[1] for k in scores if k.startswith(first + "-")}):
        if n in drop:
            missing["dropped"] += 1
            continue
        b, c = scores.get(f"{first}-{n}"), scores.get(f"{second}-{n}")
        if b is None or c is None or (isinstance(b, float) and math.isnan(b)) or (isinstance(c, float) and math.isnan(c)):
            missing["no radar score"] += 1
            continue
        bv, cv = veg_change(ndvi, f"{first}-{n}"), veg_change(ndvi, f"{second}-{n}")
        if math.isnan(bv) or math.isnan(cv):
            missing["no NDVI in a window"] += 1
            continue
        pairs.append({"n": n, "burned_score": b, "control_score": c, "burned_vc": bv, "control_vc": cv})
    return pairs, missing


def flatten_scores(raw: dict) -> dict:
    """score_run writes {"scores": {id: value}} or {id: value}; accept either."""
    if "scores" in raw and isinstance(raw["scores"], dict):
        raw = raw["scores"]
    out = {}
    for k, v in raw.items():
        if isinstance(v, dict):
            v = v.get("score")
        out[k] = v
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scores", type=Path, required=True)
    p.add_argument("--ndvi", type=Path, required=True)
    p.add_argument("--first", default="yhrl24")
    p.add_argument("--second", default="pl21")
    p.add_argument("--drop", nargs="*", default=[], help="pair numbers to leave out (a check, not the test)")
    a = p.parse_args(argv)
    scores = flatten_scores(json.loads(a.scores.read_text()))
    ndvi = json.loads(a.ndvi.read_text())
    pairs, missing = build_pairs(scores, ndvi, a.first, a.second, set(a.drop))
    out = {"pairs_scored": len(pairs), "left_out": missing}
    if len(pairs) < 30:
        out["verdict"] = "stop: fewer than 30 sites with a clear NDVI value in all four windows"
        print(json.dumps(out, indent=1))
        return 0
    half = matched_half(pairs)
    auc = auc_of(half)
    lo, hi = bootstrap(half)
    diffs = sorted(abs(p["burned_vc"] - p["control_vc"]) for p in pairs)
    out.update({
        "auc_all_pairs": round(auc_of(pairs), 3),
        "matched_half": len(half),
        "largest_change_gap_kept": round(abs(half[-1]["burned_vc"] - half[-1]["control_vc"]), 3),
        "median_change_gap_all": round(diffs[len(diffs) // 2], 3),
        "mean_veg_change_burned": round(sum(p["burned_vc"] for p in pairs) / len(pairs), 3),
        "mean_veg_change_control": round(sum(p["control_vc"] for p in pairs) / len(pairs), 3),
        "auc_matched_half": round(auc, 3),
        "interval_95": [round(lo, 3), round(hi, 3)],
        "verdict": "pass" if auc >= PASS_AUC and lo > PASS_LOWER else "fail",
    })
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
