"""How much of the cropland-minus-unsown hint is noise? Resample squares and see.

Exploratory, on seasons already seen (2019 to 2021). Reads the per-square values that
``run_h2.py`` leaves in ``planted_area/local/h2/`` and prints, per state and change,
the cropland-minus-unsown difference with a 90% interval from resampling squares
(2,000 draws with replacement, seed 2026). Prints state aggregates only.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from planted_area import realdata  # noqa: E402

LOCAL = ROOT / "local" / "h2"
DRAWS = 2000


def shares(arrays_by_year: dict[int, list[np.ndarray]], pick: np.ndarray) -> dict[int, float]:
    pooled = {year: np.concatenate([arrays[i] for i in pick]) for year, arrays in arrays_by_year.items()}
    return realdata.state_shares(pooled, realdata.H2_YEARS[0])


def main() -> int:
    truth = realdata.load_truth(ROOT / "data" / "cfsam_harvested_area.csv")
    changes = realdata.truth_changes(truth, realdata.H2_STATES, realdata.H2_YEARS)
    rng = np.random.default_rng(2026)
    print("| State | Change into | FAO | Cropland minus unsown | 90% interval | Resamples matching FAO's sign |")
    print("|---|---|---|---|---|---|")
    for state in realdata.H2_STATES:
        data = np.load(LOCAL / f"per_square_{state.replace(' ', '_')}.npz")
        n = 1 + max(int(key.split("_")[1]) for key in data.files)
        crop = {y: [data[f"crop_{i}_{y}"] for i in range(n)] for y in realdata.H2_YEARS}
        ctrl = {y: [data[f"control_{i}_{y}"] for i in range(n)] for y in realdata.H2_YEARS}
        everyone = np.arange(n)
        point_c, point_o = shares(crop, everyone), shares(ctrl, everyone)
        draws = {after: [] for after in realdata.H2_YEARS[1:]}
        for _ in range(DRAWS):
            pick = rng.integers(0, n, n)
            c, o = shares(crop, pick), shares(ctrl, pick)
            for before, after in zip(realdata.H2_YEARS, realdata.H2_YEARS[1:]):
                draws[after].append((c[after] - c[before]) - (o[after] - o[before]))
        for before, after in zip(realdata.H2_YEARS, realdata.H2_YEARS[1:]):
            point = (point_c[after] - point_c[before]) - (point_o[after] - point_o[before])
            values = np.array(draws[after])
            low, high = np.quantile(values, [0.05, 0.95])
            fao = np.sign(changes[(state, after)])
            match = float(np.mean(np.sign(values) == fao))
            print(f"| {state} | {after} | {'up' if fao > 0 else 'down'} | {point:+.3f} | {low:+.3f} to {high:+.3f} | {match:.0%} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
