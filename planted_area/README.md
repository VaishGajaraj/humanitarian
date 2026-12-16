# planted_area

**Can free radar tell whether rain-fed fields in Darfur and Kordofan were planted?**

Planting is decided in June and July, months before a harvest fails, so a drop in
planted land is an early famine signal. FAO already estimates Sudan's cultivated area
each summer. This project tests whether radar, which sees through the rainy season's
cloud, can check those estimates in conflict areas. Background and sources:
[`../research/2026-12-16-planted-area-novelty.md`](../research/2026-12-16-planted-area-novelty.md).

Status: the first real test has run. On Sentinel-1 radar over the five Darfur states,
2019 to 2021, the season-variation signal got the direction of FAO's harvest change
right in 7 of 10 state-years, the registered pass mark, but unsown land in the same
squares moved the same way in all 10. In Darfur this signal measures the season's
weather, not sowing. Full result: [`results/h2/RESULT.md`](results/h2/RESULT.md). The
test was pre-registered in [`docs/preregistration.md`](docs/preregistration.md). The
simulation numbers further down describe simulated seasons only.

## The two signals

| Signal | What it measures | Known weakness |
|---|---|---|
| `season_cv` | How much VH backscatter varies over the season. The signal in NISAR's own cropland algorithm (Sharp and others, *Remote Sensing* 17, 1094, 2025) | Grass greens with the rains too; the paper found grassland the main source of false positives in semi-arid areas (confirmed). On real Darfur radar, unsown land moved with cropland in 10 of 10 state-years (confirmed, `results/h2/`) |
| `sowing_dip` | A short, sharp drop in 12-day coherence early in the season, when soil is turned at sowing | Only works if the soil is disturbed. Darfur's fields are mostly sown by hand with a planting stick, so it is meant for Kordofan's and the east's tractor-farmed schemes (likely; critique entry 5) |

`combined_score` averages their ranks, so no weights are fit to data.

## How it is judged

Thresholds are set on a reference season at its known planted share (for real data:
a pre-war year, against FAO's estimate) and then frozen. The headline is whether the
estimated planted share in each area moves the way the true share moved in a later
season: direction agreement, correlation and error of the change. Pixel AUC is
reported beside it.

## Simulated results

`python planted_area/scripts/simulate_seasons.py --within-fields --hand-sown-share 0.5`
(20 areas, 2,000 pixels each, seed 2026, scored inside a field mask):

| Signal | Pixel AUC | Change direction right | Change correlation |
|---|---|---|---|
| Season variation (NISAR algorithm) | 0.88 | 65% of areas | 0.53 |
| Sowing dip | 0.79 | 65% | 0.71 |
| Both | 0.89 | 85% | 0.75 |

What the simulation is good for, and where it is too kind, is in
[`docs/critique.md`](docs/critique.md).

## Safety

Field-level maps show where people live and farm. Only aggregates by area and season
are ever published; per-pixel results stay in git-ignored `local/` folders, as in
`sudan_radar/`.

## Running

```
cd planted_area
python -m pip install -e ".[test]"
python -m pytest
```
