# Pre-registration: what this study will test, fixed before any real data

Written 15 December 2026, before any real radar scene has been scored. The point is
that the thresholds and the success test cannot drift towards whatever the data
happens to show. Any later change is added below as a dated amendment with its
reason, and the original stays as it was.

## Hypotheses

1. **C-band dry season.** Sentinel-1 backscatter change separates burned from control
   settlements in the dry season with an AUC of at least 0.70.
2. **Rainy season penalty.** The same signal does worse in the rainy season (June to
   September) than in the dry season.
3. **L-band in the rain.** For events after NISAR's public data began (17 June 2026),
   L-band coherence drop from GSLC pairs beats C-band backscatter in the rainy season.

A result that fails a hypothesis is still a result, and it will be reported the same
way as one that passes.

## Fixed settings

| Setting | Value | Where it lives |
|---|---|---|
| Change signal, backscatter | absolute Welch t on dB | `change.amplitude_change` |
| Change signal, coherence | drop relative to pre-event mean, pixels below 0.4 pre-event coherence excluded | `change.coherence_drop` |
| Footprint score | 75th percentile inside the footprint | `change.footprint_score` |
| Target grid | 10 m, UTM, 500 m buffer | `loaders.grid_for` |
| Coherence window | 5 by 5 GSLC pixels | `coherence.coherence_from_slc` |
| Baseline search | 180 days before the window | `plan_run.PRE_DAYS` |
| Post-event search | 60 days after the window | `plan_run --post-days` |
| Minimum stack | 2 scenes before and 2 after, one track | `search.plan_stacks` |
| Backscatter threshold | 3.0 | `score_run --threshold` |
| Coherence threshold | 0.30 | `score_run --threshold` |
| Smallest reported group | 5 sites per class | `validate.public_summary` |

AUC, the headline number, does not depend on either threshold. The thresholds only
set the detection and false alarm rates.

## Ground truth

- **Burned:** settlements named as burned in a published report with a dated window
  (first table: Yale HRL's 41 North Darfur communities, March to June 2024). Labels
  are taken as the source gives them.
- **Control:** settlements in the same localities, scored over the same windows, with
  no damage reported in any source used. As many controls as burned sites. Chosen
  before their scores are seen, by someone looking only at the source reports and
  optical imagery, never at radar.
- **Exclusions:** a site is dropped only for no usable stack or no footprint, and
  the count of dropped sites is reported.

## What gets published

Only the aggregate summary that `score_run.py` prints: counts, AUC, and detection and
false alarm rates, by season, with small groups withheld. No per-site scores, no
maps, no footprints, no new detections. Wording follows `guardrails.public_wording`:
radar change is "consistent with destruction", and the cause is not determined.

## Amendments

### Amendment 1, 16 December 2026: an exploratory ring-corrected score

Still before any real radar scene has been scored.

**What is added.** A second, exploratory score: the footprint score minus the median
change in a band of land 100 m to 400 m outside the footprint
(`change.background_corrected_score`, `loaders.ring_mask`, `score_run --background ring`).
It is reported beside the pre-registered score, never in place of it, and it is not
used to judge hypotheses 1 to 3.

**Why.** The simulated run (`scripts/simulate_village_run.py`) showed that in the rainy
season the whole scene loses coherence, so most control villages pass the 0.30
coherence threshold and the false alarm rate becomes useless (0.60 in the simulation,
against 0.05 with the ring correction). AUC held up better, but an investigator
works from a threshold, not from an AUC.

**What does not change.** Every setting in the table above, the hypotheses, and the
publication rules. The ring band's size (100 m gap, 300 m wide) is fixed here, before
any real data, so it cannot be tuned to the results either.

### Amendment 2, 16 December 2026: the coherence estimator moved, unchanged

Still before any real radar scene has been scored.

The NISAR readers now call `understory_core.l2_products` in the Understory repo,
which holds the project's NISAR code, and `coherence.py` was removed from this
package. The estimator there (`windowed_coherence`) is the same boxcar estimator,
line for line, and the window is still 5 by 5 GSLC pixels, fixed in
`loaders.read_nisar_gslc_pair`. No setting, hypothesis or publication rule changes;
only the "where it lives" entry for the coherence window in the table above is out of
date.

### Amendment 3, 16 December 2026: placebo-year controls, fixed footprints and track

Still before any real radar scene has been scored. Written after checking only which
Sentinel-1 scenes the catalogue holds over the area (counts by year, platform and
track), and nothing about what the scenes show.

**Controls change.** The plan above asked for unburned villages in the same
localities, picked from optical imagery. That cannot be done well here. Yale's table
lists only razed communities, and in an active conflict a nearby village with no
report may simply be a burning nobody reported, which would put burned sites in the
control class. So the controls are the same 41 sites in years before the war, over
the same calendar dates:

- **Primary:** 31 March to 12 June 2021 (`data/controls_placebo_2021.csv`, ids `pl21-NN`).
- **Secondary:** 31 March to 12 June 2020 (`data/controls_placebo_2020.csv`, ids `pl20-NN`),
  scored separately, to show whether the answer depends on which earlier year is used.

Each site is compared with itself, so building materials, layout, soil and terrain
are the same in both classes. What differs is the year (rainfall timing above all)
and the burning. The control label is "likely": a community that was standing to be
razed in 2024 most probably stood through 2020 and 2021, but no source was checked
for damage in those years.

2022 was considered and dropped: over these sites the catalogue holds no scenes from
January to March 2022, and its before-scenes would come from Sentinel-1B and its
after-scenes from Sentinel-1A.

**Track fixed.** Every site, in every year, uses descending relative orbit 138
(`fetch_pc_rtc.py --relative-orbit 138`), the only track with scenes over the area in
all three years. The 2024 stacks come from Sentinel-1A and the 2020 and 2021 stacks
from Sentinel-1B, since only one of the two imaged this area in each period. Before
and after scenes within one site always come from the same satellite, so calibration
differences between the two cancel in the change score. A site with no usable stack
on that track is dropped and counted.

**Footprints.** Yale's table gives one point per community, not an outline. Each
footprint is a disc of 200 m radius around that point. The points were copied from
the report's Appendix F twice, in different column orders, and the two copies agree
on all 41 rows. They are kept in `local/` and never committed.

**Polarisation.** VV is primary. VH is scored too and reported as secondary.

**What this table can and cannot test.** By the season rule in `events.rainy_season`,
which is not changed, every window here touches June, so every site falls in the
rainy-season group and the after-scenes (mid June to mid August) fall at the start
of the rains. This table therefore says nothing about hypothesis 1 (dry season) and
can only speak to how the signal does in the rainy-season group. Thresholds, the
footprint score, the stack rules and the publication rules are unchanged.

**One added exploratory number.** Because each site has its own control, the share of
sites whose 2024 score is higher than their 2021 score is also reported, as a paired
check. It is exploratory and does not judge any hypothesis.

**Known weaknesses, written down now.** Point footprints may miss part of a large
community or include open ground. The closest pair of sites is under 1 km apart, so
for a few sites the ring used by the amendment 1 score can overlap a neighbour's
disc. Damage to these sites before October 2023 would fall inside the 2024
before-scenes and lower their scores. A difference in when the rains started between
2024 and 2021 shows up as a difference between the classes that has nothing to do
with burning; the ring-corrected score is the check on that.
