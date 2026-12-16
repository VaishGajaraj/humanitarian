"""MADE-UP DATA FOR TESTING THE CODE ONLY. Never a source for any result, ledger or post.

Run both signals on simulated areas: a reference season, then a war season.

Thresholds are calibrated on the reference season only, at its known planted share,
as a real run would calibrate on a pre-war year. They are then applied unchanged to
the war season, where planting fell by a different amount in each area. Prints
pixel AUCs and how well each signal tracked the change in planted share.

    python planted_area/tests/fixtures/fake_season_run.py --hand-sown-share 0.5

All numbers describe the simulation, not Sudan.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from planted_area.evaluate import auc, calibrate_threshold, change_tracking, planted_share  # noqa: E402
from planted_area.signals import combined_score, season_cv, sowing_dip  # noqa: E402
from fake_seasons import simulate_area  # noqa: E402

EARLY_PAIRS = slice(3, 8)  # pairs starting from about early June to early August


def scores_for(season, *, within_fields: bool) -> dict[str, np.ndarray]:
    cv = season_cv(season.vh)
    dip = sowing_dip(season.coherence, window=EARLY_PAIRS)
    scores = {"cv (NISAR cropland algorithm)": cv, "sowing dip": dip, "both": combined_score(cv, dip)}
    if within_fields:  # as if a pre-war field mask were applied: score only fields
        outside = ~np.isin(season.land, ["planted_ploughed", "planted_hand", "fallow"])
        for score in scores.values():
            score[outside] = np.nan
    return scores


def run(*, areas: int, pixels: int, hand_sown_share: float, seed: int, within_fields: bool = False) -> dict:
    rng = np.random.default_rng(seed)
    reference, later = [], []
    for _ in range(areas):
        share_ref = rng.uniform(0.25, 0.5)
        share_war = share_ref * rng.uniform(0.2, 1.1)
        reference.append(simulate_area(rng, planted_share=share_ref, pixels=pixels, hand_sown_share=hand_sown_share))
        later.append(simulate_area(rng, planted_share=min(share_war, 0.6), pixels=pixels, hand_sown_share=hand_sown_share))

    results = {}
    ref_scores = [scores_for(season, within_fields=within_fields) for season in reference]
    war_scores = [scores_for(season, within_fields=within_fields) for season in later]
    scored = np.concatenate([np.isfinite(scores["both"]) for scores in ref_scores])
    pooled_share = float(np.mean(np.concatenate([season.planted for season in reference])[scored]))
    for name in ref_scores[0]:
        pooled = np.concatenate([scores[name] for scores in ref_scores])
        threshold = calibrate_threshold(pooled, pooled_share)
        ref_est = {
            str(i): (_true_share(season, scores), planted_share(scores[name], threshold))
            for i, (season, scores) in enumerate(zip(reference, ref_scores))
        }
        war_est = {
            str(i): (_true_share(season, scores), planted_share(scores[name], threshold))
            for i, (season, scores) in enumerate(zip(later, war_scores))
        }
        results[name] = {
            "auc_reference": round(auc(pooled, np.concatenate([s.planted for s in reference])), 3),
            "auc_war": round(
                auc(np.concatenate([s[name] for s in war_scores]), np.concatenate([s.planted for s in later])), 3
            ),
            **{key: round(value, 3) for key, value in change_tracking(ref_est, war_est).items()},
        }
    return results


def _true_share(season, scores) -> float:
    return float(season.planted[np.isfinite(scores["both"])].mean())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--areas", type=int, default=20)
    parser.add_argument("--pixels", type=int, default=2000)
    parser.add_argument("--hand-sown-share", type=float, default=0.5)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--within-fields", action="store_true", help="score only field pixels, as with a field mask")
    args = parser.parse_args(argv)
    summary = {
        "simulated": True,
        "hand_sown_share": args.hand_sown_share,
        "within_fields": args.within_fields,
        "signals": run(
            areas=args.areas, pixels=args.pixels, hand_sown_share=args.hand_sown_share, seed=args.seed,
            within_fields=args.within_fields,
        ),
    }
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
