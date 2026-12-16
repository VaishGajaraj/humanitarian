"""MADE-UP DATA FOR TESTING THE CODE ONLY. Never a source for any result, ledger or post.

Simulated rain-fed seasons, to exercise the signals before any real data.

Every number here is an assumption, chosen to be plausible for Sahelian rain-fed
farming, not measured in Sudan. The simulation is for checking the code and seeing
how the known confounds bite. It cannot say how well the signals work on real
fields.

Land in an area is one of:

* planted field, ploughed: the soil is turned at sowing, then a crop grows;
* planted field, hand-sown: seed is dropped into small holes with little soil
  disturbance, then a crop grows;
* fallow field: not planted this season; grass and weeds come back;
* rangeland grass;
* bare ground.

The rains start on a date that varies by area. Grass greens from the onset; crops
from their sowing date, a little later, and they grow taller. The pair of radar
passes that spans the onset loses some coherence everywhere, because the soil gets
wet.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

REVISIT_DAYS = 12
FIRST_DAY = 121  # 1 May
N_SCENES = 15  # into mid-October
FIELD_SHARE = 0.6  # share of an area's pixels that are fields (planted or fallow)
RANGELAND_SHARE = 0.3  # the rest is bare ground
DRY_SOIL_VH = 0.004  # linear VH backscatter of dry bare soil (about -24 dB)
LOOKS = 5  # speckle looks after terrain correction


@dataclass(frozen=True)
class Season:
    vh: np.ndarray  # (scenes, pixels), linear power
    coherence: np.ndarray  # (scenes - 1, pixels), consecutive pairs
    planted: np.ndarray  # (pixels,), bool
    land: np.ndarray  # (pixels,), str class names
    days: np.ndarray  # (scenes,), day of year


def simulate_area(
    rng: np.random.Generator,
    *,
    planted_share: float,
    pixels: int = 2000,
    hand_sown_share: float = 0.5,
    grass_peak: tuple[float, float] = (0.010, 0.025),
) -> Season:
    """One area's season. ``planted_share`` is of all pixels and cannot exceed the field share."""

    if not 0.0 <= planted_share <= FIELD_SHARE:
        raise ValueError(f"planted_share must be between 0 and {FIELD_SHARE}")
    days = FIRST_DAY + REVISIT_DAYS * np.arange(N_SCENES)
    onset = rng.uniform(165, 195)
    area_grass_peak = rng.uniform(*grass_peak)

    n_planted = int(round(planted_share * pixels))
    n_fallow = int(round(FIELD_SHARE * pixels)) - n_planted
    n_range = int(round(RANGELAND_SHARE * pixels))
    n_bare = pixels - n_planted - n_fallow - n_range
    hand = rng.random(n_planted) < hand_sown_share
    land = np.array(
        ["planted_hand" if h else "planted_ploughed" for h in hand]
        + ["fallow"] * n_fallow
        + ["rangeland"] * n_range
        + ["bare"] * n_bare
    )
    planted = np.char.startswith(land, "planted")

    # Vegetation fraction per pixel and scene, 0 to 1.
    start = np.where(planted, onset + rng.uniform(0, 20, pixels), onset)
    peak = np.select(
        [planted, land == "fallow", land == "rangeland"],
        [
            rng.uniform(0.020, 0.045, pixels),
            area_grass_peak * rng.uniform(0.6, 1.0, pixels),
            area_grass_peak * rng.uniform(0.8, 1.2, pixels),
        ],
        default=0.0,
    )
    growth_mid = np.where(planted, 35.0, 30.0)
    t = days[:, None] - start[None, :]
    veg = 1.0 / (1.0 + np.exp(-(t - growth_mid) / 8.0))
    veg *= 1.0 / (1.0 + np.exp((t - 100.0) / 10.0))  # senescence
    veg[t < 0] = 0.0

    wet = np.where(days[:, None] > onset, 1.4, 1.0)
    mean_vh = DRY_SOIL_VH * wet + peak[None, :] * veg
    vh = rng.gamma(LOOKS, mean_vh / LOOKS)

    # Coherence of consecutive pairs.
    veg_pair = (veg[:-1] + veg[1:]) / 2.0
    coherence = 0.1 + 0.65 * np.exp(-3.0 * veg_pair)
    spans_onset = (days[:-1] < onset) & (days[1:] >= onset)
    coherence[spans_onset] *= 0.7
    sow = start
    spans_sowing = (days[:-1, None] < sow[None, :]) & (days[1:, None] >= sow[None, :])
    ploughed = land == "planted_ploughed"
    hand_sown = land == "planted_hand"
    coherence = np.where(spans_sowing & ploughed[None, :], 0.12, coherence)
    coherence = np.where(spans_sowing & hand_sown[None, :], coherence * 0.7, coherence)
    coherence = np.clip(coherence + rng.normal(0, 0.04, coherence.shape), 0.0, 1.0)

    return Season(vh=vh, coherence=coherence, planted=planted, land=land, days=days)
