"""MADE-UP DATA FOR TESTING THE CODE ONLY. Never a source for any result, ledger or post.

End-to-end run on synthetic scenes, to check the pipeline before real data.

Simulates settlements on arid ground. Burned ones lose backscatter and coherence after
their event; controls do not. Some events fall in the rainy season, where ground
moisture adds noise. The script scores every settlement with both signals and prints
the same aggregate summary a real run would publish.

    python sudan_radar/tests/fixtures/fake_plumbing_check.py

Numbers here say nothing about Sudan. They only show the code path works and give a
sense of how the summary reads.
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from sudan_radar.change import amplitude_change, coherence_drop, footprint_score  # noqa: E402
from sudan_radar.events import EventKind, GroundTruthEvent  # noqa: E402
from sudan_radar.guardrails import ClaimLabel  # noqa: E402
from sudan_radar.validate import evaluate_by_season, public_summary  # noqa: E402

GRID = (24, 24)


def simulate(burned: bool, rainy: bool, rng: np.random.Generator):
    mask = np.zeros(GRID, dtype=bool)
    mask[8:14, 8:14] = True
    noise = 0.06 if rainy else 0.03
    pre_amp = rng.gamma(8.0, 0.02, size=(12, *GRID))
    post_amp = rng.gamma(8.0, 0.02, size=(5, *GRID))
    pre_coh = np.clip(rng.normal(0.75, noise, size=(6, *GRID)), 0, 1)
    post_coh = np.clip(rng.normal(0.75 - (0.15 if rainy else 0.0), noise, size=(3, *GRID)), 0, 1)
    if burned:
        damaged = mask & (rng.random(GRID) < 0.6)  # villages are rarely burned end to end
        post_amp[:, damaged] *= 0.45
        post_coh[:, damaged] = np.clip(rng.normal(0.3, 0.08, size=(3, int(damaged.sum()))), 0, 1)
    return mask, pre_amp, post_amp, pre_coh, post_coh


def main() -> int:
    rng = np.random.default_rng(2026)
    events: list[GroundTruthEvent] = []
    amp_scores: dict[str, float] = {}
    coh_scores: dict[str, float] = {}
    for index in range(40):
        kind = EventKind.BURNED if index % 2 == 0 else EventKind.CONTROL
        rainy = index % 4 in (0, 1)
        start, end = (date(2026, 7, 1), date(2026, 7, 13)) if rainy else (date(2026, 11, 1), date(2026, 11, 13))
        event = GroundTruthEvent(
            event_id=f"syn-{index:02d}",
            kind=kind,
            source_org="Synthetic",
            source_url="https://example.org/synthetic",
            state="Synthetic",
            locality="Synthetic",
            window_start=start,
            window_end=end,
            label=ClaimLabel.UNVERIFIED,
        )
        events.append(event)
        mask, pre_amp, post_amp, pre_coh, post_coh = simulate(kind is EventKind.BURNED, rainy, rng)
        amp_scores[event.event_id] = footprint_score(amplitude_change(pre_amp, post_amp), mask)
        coh_scores[event.event_id] = footprint_score(coherence_drop(pre_coh, post_coh), mask)

    output = {
        "backscatter": public_summary(evaluate_by_season(events, amp_scores, threshold=3.0), sensor="synthetic"),
        "coherence": public_summary(evaluate_by_season(events, coh_scores, threshold=0.3), sensor="synthetic"),
    }
    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
