# Pre-registration: can free radar track planted farmland in Sudan's rain-fed belt?

Written 16 December 2026, before any real radar scene has been scored for this
project. Thresholds, areas, seasons and the success test are fixed here so they
cannot drift towards what the data shows. Later changes go below as dated
amendments, with the reason; the original text stays.

## What the radar record allows

The coverage ledger (`gapwatch/ledger/`) settles which seasons can be tested at all.
Sudan had free Sentinel-1 radar in 2019 to 2021 (0 to 2% of the country dark in the
rainy quarters) and from mid-2025 on (0% dark from 2025 Q3). From 2022 Q1 to 2025 Q1,
82 to 91% of it was dark. So the war's first three rainy seasons (2023 and 2024, and
the pre-war 2022 season) have almost no free radar, and nothing here can measure them
[confirmed for one archive]. This study tests the method on pre-war seasons, then
applies it to 2025 and later.

## Farming systems

Critique entry 5: Darfur's farmland is almost all traditional and hand-sown with a
planting stick; Kordofan and the east have large semi-mechanized (tractor) schemes
[likely]. A state is **semi-mechanized** in this study if FAO's CFSAM tables list
semi-mechanized rain-fed area for it in the reference season, and **traditional**
otherwise. The split is taken from the tables before any score is seen.

## Hypotheses

1. **Semi-mechanized states, both signals.** The combined score (`combined_score` of
   `season_cv` and `sowing_dip`) gets the direction of year-on-year change in
   rain-fed planted share right in at least 70% of state-season pairs, 2019 to 2021.
2. **Traditional states, one signal.** `season_cv` alone does the same in at least
   70% of state-season pairs. Expected to do worse than hypothesis 1, because grass
   greening moves it (critique entry 1).
3. **The sowing dip needs ploughing.** Inside the cropland mask, `sowing_dip`
   separates the semi-mechanized states' cropland from their rangeland with an AUC
   at least 0.10 higher than it does in the traditional states. If it does not, entry
   5's reading of the farming systems is wrong, or the dip is not caused by tillage.

Two seasons of change (2019 to 2020, 2020 to 2021) over about 8 semi-mechanized and
8 traditional states gives roughly 16 pairs a hypothesis. That is small; a pass at
70% on 16 pairs is suggestive, not proof, and will be written up that way.

## Fixed settings

| Setting | Value | Where it lives |
|---|---|---|
| Season stack | Sentinel-1 VH, 1 May to 15 October, one relative orbit per area | `simulate.FIRST_DAY`, `N_SCENES` (real loader to follow) |
| Season signal | coefficient of variation of linear VH | `signals.season_cv` |
| Sowing window | coherence pairs starting 1 June to 31 July | `signals.sowing_dip(window=...)` |
| Combination | mean of ranks, no fitted weights | `signals.combined_score` |
| Cropland mask | a public cropland product, chosen and frozen before scoring (ESA WorldCereal temporary crops, else ESA WorldCover cropland) | to be written in amendment 1 |
| Threshold | set per state on 2019 at the reference planted share, then frozen | `evaluate.calibrate_threshold` |
| Smallest reported area | 200 pixels | `evaluate.MIN_PIXELS_PER_AREA` |
| Headline | direction agreement; correlation and error of the change beside it | `evaluate.change_tracking` |

## Ground truth

- **Reference shares and changes:** FAO's Crop and Food Supply Assessment Mission
  reports, Table "Cereal area harvested by State/Scheme/Sector" (for example the 2020
  mission, published 2 April 2021). These are survey-based estimates from state
  teams, checked by field visits, not satellite estimates, so they are independent of
  radar [confirmed for the 2020 report].
- **Known mismatch:** the tables give harvested area, not planted area. Fields that
  were planted and failed count in radar but not in the table. In a drought year this
  pulls the comparison apart; the 2019 to 2021 rains will be stated in the write-up.
- **Rain-fed only:** irrigated schemes are left out of both sides.

## Data access

`season_cv` needs only backscatter (GRD), which Planetary Computer serves and this
machine reads. `sowing_dip` needs coherence, which needs complex (SLC) scenes from
NASA's ASF; those are refused from this machine and are large. Hypotheses 1 and 3
wait until SLC pairs can be processed (in GitHub's runners or on Vaish's machine).
Hypothesis 2 can run first. Running 2 before 1 and 3 is fixed here, so its result
cannot steer how 1 and 3 are run.

## What gets published

State-level, season-level aggregates only: estimated and FAO shares, direction
agreement, correlation, error, AUC. No field maps, no pixel results, no cropland
outlines; these stay in git-ignored `local/` folders.

## Amendments

None yet.
