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

### Amendment 4, 16 December 2026: a second, dry-season event table

Written after the first real run (amendment 3, results in `docs/critique.md`) and
before any scene of this second table has been downloaded or scored. Checked
beforehand: only which Sentinel-1 scenes the catalogue holds over Kutum locality, by
year, platform and track.

**Why.** Every window in the first table touched June, so its after-scenes fell in the
early rains and hypothesis 1 (dry season) was never tested. Yale HRL's report on 14
communities burned in Kutum locality between 2 and 12 October 2024 gives a window
that the season rule in `events.rainy_season`, unchanged, puts in the dry season. The
after-scenes (13 October to 11 December) fall after the rains end.

**Events.** `data/events_yale_hrl_kutum_oct2024.csv`, ids `yk24-01` to `yk24-14`, one
window for all, 2 to 12 October 2024, the report's own overall dates. The report's
per-community windows all fall inside it. Its coordinates were copied twice, from the
summary table and from the community pages; they agree. Footprints are 200 m discs,
kept in `local/`.

**Controls.** The same 14 sites over 2 to 12 October:

- **Primary: 2022** (`data/controls_placebo_kutum_2022.csv`, ids `pk22-NN`). Pre-war,
  and imaged by Sentinel-1A on track 138 like 2024, with about the same number of
  scenes, so satellite and stack size match.
- **Secondary: 2021** (`pk21-NN`), Sentinel-1B on track 138.
- **Year-to-year check:** 2022 against 2021, both pre-war, reported beside the paired
  check, because the first run showed that the year alone can move the score as much
  as anything else.

**Everything else** is as in the table above and amendment 3: track 138 only, VV
primary and VH secondary, the backscatter threshold of 3.0, the 75th percentile, the
ring-corrected score as exploratory, groups under 5 withheld.

**One processing fix, applying to both classes.** Around Kutum some passes are cut
into two adjacent frames, so a site near the cut appears twice on the same day.
Counted as two scenes, that date would weigh double in the t-statistic. The fetch
step now treats each track and day as one scene and mosaics its frames
(`fetch_pc_rtc._one_per_day`). The first run had no same-day duplicates, so its
results are unchanged.

**Known weaknesses, written down now.** Fourteen sites per class is small; an AUC
from 14 against 14 has a wide margin. The 180-day before-stack reaches back into the
rainy season (April to October), so before-scenes vary a lot and the t-statistic
will be damped for both classes. The communities are within a few kilometres of each
other, so one bad year in that area moves them all together.

**What would count.** Hypothesis 1 passes if the VV AUC against 2022 is at least
0.70. It fails otherwise, including if the year-to-year check shows the 2022 against
2021 difference to be as large as the 2024 against 2022 one.

### Amendment 5, 16 December 2026: a dry-months step test on the first table

Written after the dry-season table of amendment 4 could not run (Sentinel-1 barely
imaged those sites in 2022 to 2024; see `docs/critique.md`), and before any scene
dated inside the January to May window below has been scored. Checked beforehand:
only how many track-138 dates the catalogue holds for the 41 sites from January to
May of 2024, 2021 and 2020, by platform. Medians: 4, 8 and 7 dates before 31 March,
and 5 in each year from 31 March to 31 May. 2024 is Sentinel-1A; 2021 and 2020 are
Sentinel-1B.

**Why.** No burning reported since 2022 with published locations has Sentinel-1
coverage that this study can use. Yale HRL's 2025 reports on North Darfur list
communities by name only, with no coordinates. The first table can still answer a
cleaner question than the first run asked. Its after-stack fell in the rains; this
test uses only dates from January to the end of May, which the study's own season
rule (`events.RAINY_MONTHS`, unchanged) counts as dry. And instead of comparing a
site in 2024 with itself in another year, it compares each site with the land
around it on the same date, so whatever the year does to the whole area cancels.

**Signal.** For each date, the median backscatter in dB inside the 200 m footprint
minus the median in the ring 100 to 400 m outside it (`series.local_contrast_db`).
VV primary, VH secondary.

**Series.** Track 138 only, frames of one day merged. The last 4 dates before the
event's window start (31 March), then every date from 31 March to 31 May of the same
year (`series.select_series`). A site needs at least 2 dates on each side. A fixed 4
dates before the window keeps the classes comparable, since 2024 had about half the
passes of 2020 and 2021.

**Score, pre-registered.** `step`: the largest |Welch t| over every cut of the series
into before and after, with the first after-date on or after 31 March and at least 2
dates on each side (`series.max_split_t`). Nobody needs to know the day each village
burned. The maximum inflates every series alike, so it means something only against
controls cut the same way.

**Score, exploratory.** `shift`: the mean contrast of the last 2 dates minus the mean
of the dates before the window, signed. Its AUC is reported in either direction, with
no pass mark, because whether burned thatch makes a village darker or brighter at
C-band is not known in advance.

**Controls.** As in amendment 3: the same 41 sites in 2021 (primary) and 2020
(secondary), same calendar dates. Year-to-year check: 2021 against 2020.

**Threshold.** 3.0 on `step`, which only sets the detection and false-alarm rates.

**What would count.** The method passes if the VV `step` AUC is at least 0.70
against 2021 and at least 0.70 against 2020. It fails otherwise. It is inconclusive
if the 2021 against 2020 AUC is as far from 0.5 as the weaker of the two.

**Known weaknesses, written down now.** Communities razed after 31 May (the window
runs to 12 June; Yale's own images date two of them to early June) can show no step,
so they count against the method. A village whose surrounding fields burned too will
show little contrast change. Points from a report, drawn as 200 m discs, may sit off
the houses. Forty-one sites in a cluster share one weather history. With 4 to 5
dates on each side, a single noisy date can carry the maximum.

## Amendment 6 (16 December 2026): cross-polarised darkening, direction fixed in advance

Written after amendment 5's results and before any new event set has been chosen or
any new image looked at.

**Why.** Amendment 5's pre-registered test failed, but its exploratory `shift` score
on the VH channel pointed one way: razed villages got darker relative to their ring
(see `critique.md`). That was found by looking, so it proves nothing on the same
data. This amendment fixes the direction now, so a new event set can test it.

**Score.** VH `shift` exactly as amendment 5 defines it (mean contrast of the last 2
dates minus the mean of the 4 dates before the window), with the sign flipped so that
darkening scores high.

**Data.** Any future table of razings with published locations and a dated window,
not the 41 sites of the 2024 table, with at least 2 Sentinel-1 or NISAR dates on each
side on one track. Controls are the same sites in two earlier years on the same
calendar dates, chosen before scoring.

**What would count.** Pass if the flipped VH `shift` AUC is at least 0.70 against
both control years, and the year-to-year AUC is within 0.10 of 0.5. Fail otherwise.
VV is reported but has no pass mark.

**Known weaknesses.** At C-band the cross-polarised return comes mostly from
volume scattering (vegetation, thatch, fences); a village whose surroundings were
cleared or burned too may show no contrast change. A dry-season event set would have
little vegetation to lose. The 2024 hint may come from the season (razings at the
start of the rains) rather than the razing.

## Amendment 7 (17 December 2026): why is the 2024 AUC reversed?

Written before any building footprint, Sentinel-2 scene or vegetation index for these
sites has been pulled, and before the primary scores have been rerun. ROADMAP item 3
under "Next directions from the literature".

**Why.** The primary test gave an AUC of 0.21: the razed villages changed less than
the same sites in 2021. A reversed result needs explaining, not only reporting. Two
explanations are testable with open data: the 2024 season changed the land around the
sites differently from the control year (vegetation), and the smallest villages have
too little built material for C-band to see their loss (size).

**Scores.** The primary VV backscatter change score exactly as in the main
pre-registration (`--background none`), rerun with `score_run.py` on the scenes already
downloaded, against the 2021 controls. The 2020 controls are reported, without a pass
mark.

**H7a, vegetation matching.** For each site and year, the median Sentinel-2 L2A NDVI
inside the 200 m disc over clear pixels (scene classification classes 4 and 5), in the
same pre and post windows as the radar scenes, from Planetary Computer. Vegetation change
is post minus pre. Keep the half of the 41 site pairs (2024 against 2021) with the
smallest absolute difference in vegetation change; ties go to the lower event id. Pass
if the AUC on that half is at least 0.35 and the lower end of its 95% bootstrap interval
(2,000 resamples of sites, seed 7) is above 0.21. Fail otherwise. If fewer than 30 sites
have a clear NDVI value in all four windows, report the count and stop.

**H7b, village size.** For each site, the total footprint area of buildings inside the
200 m disc from Microsoft's Global ML Building Footprints (Planetary Computer
`ms-buildings`). If fewer than 30 of the 41 discs hold any building there, use Google's
Open Buildings v3 (confidence at least 0.7) instead and say so. Split the 41 into
terciles by area (14, 13, 14, smallest first; ties go to the lower event id). Pass if the
AUC in the top tercile exceeds the bottom tercile's by at least 0.10. The difference's
bootstrap interval (same settings) is reported; with about 14 sites a group, it will be
wide, and the result is labelled likely at best.

**Exploratory, no pass mark.** The 28 communities Yale's report lists with no visible
pattern of life afterwards against the 13 with some, if the report's appendix gives that
status per community in a form that can be matched to the event ids without positions.

**Publishing.** AUCs, intervals and tercile cut points in square metres rounded to the
nearest 500 only. Per-site areas, NDVI values and scores stay in `local/`.

**Known weaknesses.** Building footprint models miss thatch and mud huts, so small
villages may read as empty; that would push H7b towards failing. Clear Sentinel-2 views
in the rains (June onwards) may be few. Both tests reuse the 41 sites that produced the
0.21, so a pass explains that result; it does not show radar can detect razings.


**Amendment 7 outcome (18 December 2026).** H7b passed; H7a not run (Sentinel-2 pixel
host not reachable from this session). Results and deviations in `critique.md`.
**H7a outcome (19 December 2026):** fails (matched-half AUC 0.34, 0.19 to 0.47). See
`critique.md`.

**Notes fixed before H7a runs (19 December 2026).** Written after the Sentinel-2 image
host was allowed and before any Sentinel-2 pixel has been read. (1) Scenes processed with
baseline 04.00 or later (from 25 January 2022) carry a reflectance offset of 1,000 that
earlier scenes do not; it is subtracted before NDVI, or the 2024 and 2021 values are not
comparable. (2) The disc is the 200 m disc around each community's appendix point, as
the radar footprints. (3) The radar scores are recomputed from scenes fetched again
(primary VV, track 138, threshold 3.0) because the earlier scenes are not on this
machine; the primary AUC is reported next to the 0.21 it should reproduce. (4) H7a is
scored as written on all scored pairs; a second line drops the three pairs whose windows
differ (yhrl24-28, -29, -34; see `critique.md`, 19 December) and is labelled a check, not
the test.

## Amendment 8 (19 December 2026): does the MODIS fire record see the 2003-04 Darfur burnings?

Written after downloading the US State Department's "Darfur Damaged and Destroyed
Villages" list (Humanitarian Data Exchange, CC0, December 2010; 9,183 rows) and reading
only its column summaries and metadata, and before any MODIS fire data for 2000 to 2004
has been read.

**Why.** MODIS (Terra from 2000, Aqua from July 2002) is the only open fire record old
enough for the 2003-04 Darfur burnings. The 2024 test (`fire_flags.md`) could not tell how
much a fire record flatters itself, because every open list of 2024 burnings was partly
found with fire data. The 2010 list describes its method only as confirmed with "a high
degree of confidence", conservative, by year; its metadata names no fire product
[likely: the list was built from imagery and reports, not fire detections; unverified].
That makes it the best fire-independent test set open data offers.

**Sets.** Burned: rows with status DESTROYED whose year range lies within 2003 to 2004
(YR_RANGE1 and YR_RANGE2 both 2003 or 2004). Damaged: the same with status DAMAGED,
reported separately. Comparison: rows with status NO DAMAGE whose position falls in a
0.5 degree cell that holds at least one burned row. Positions are the list's decimal
degrees; rows without a position are dropped and counted.

**Flag.** A village is flagged when any MODIS daily fire mask pixel (MOD14A1 or MYD14A1,
collection 6.1, Planetary Computer; class 7, 8 or 9) whose centre lies within 1 km of
the village point shows fire on any day from 1 January 2003 to 31 December 2004. Same
radius and classes as the 2024 MODIS check.

**H8a, fire record against no damage.** Pass if the burned flag rate exceeds the
comparison rate by at least 15 points and the lower end of the 95% interval of the
difference is above zero. Interval: 2,000 resamples of 0.5 degree cells, seed 7.

**H8b, against the same villages before the war.** Terra only (Aqua did not fly before
July 2002), burned villages, flag rate from 1 January 2003 to 31 December 2004 against
1 March 2000 to 28 February 2002 (the same length of record, about two years). Pass if
the war-years rate exceeds the pre-war rate by at least 10 points and the lower end of
the interval (same settings) is above zero.

**Reported, no pass mark.** The burned flag rate itself with its interval (the share of
confirmed burnings the open fire record holds); by year confirmed (2003, 2004,
2003/2004); by size (terciles of the list's upper structure count); damaged rows.

**Publishing.** Rates, counts and intervals for the whole of Darfur only. No village name
or position, and nothing finer than the whole list, leaves `local/`.

**Known weaknesses.** Dry-season burning of grass and fields near villages flags the
comparison set too, which is why H8a compares rather than counts. NO DAMAGE rows carry no
date, so they may have been checked in any year to 2010. A village burned before 2003 or
burned again later is still in the burned set. Positions may be off by hundreds of metres
(the metadata says accuracy is not assured), which pushes both rates down alike. Year
ranges may record when damage was confirmed rather than when it happened.

**Amendment 8 outcome (19 December 2026).** H8a and H8b both pass; 25% of confirmed
burnings flagged. See `darfur_2003_fire.md`.

## Amendment 9 (20 December 2026): is wet ground the reason for the reversal?

Written after H7a failed (vegetation does not explain why burned villages changed less on
radar than the same ground in 2021) and before any rainfall value for these sites has
been read. Checked beforehand only that CHIRPS v3 pentad files for Africa exist for
2020 to 2024 on the Climate Hazards Center's server.

**Why.** Radar backscatter rises when soil is wet. If the ground was wetter when the
2021 "after" images were taken than when the 2024 ones were, the 2021 sites would show
more change for a reason that has nothing to do with burning.

**Rain value.** CHIRPS v3 pentad totals (Africa, 0.05 degree cells; a pentad is a
five-day block, six to a month, the sixth running to the month's end). For each scene
used in a site's radar score, the rain in the pentad that holds the scene's date plus
the pentad before it, at the cell holding the site's appendix point. A site-year's
wetness change is the mean over its after-scenes minus the mean over its before-scenes,
in millimetres.

**H9, wetness matching.** Same design as H7a: pair yhrl24-NN with pl21-NN, keep the half
of scored pairs (rounded down) with the smallest absolute difference in wetness change,
ties to the lower id. Pass if the AUC on that half is at least 0.35 and the lower end of
its 95% bootstrap interval (2,000 resamples of pairs, seed 7) is above 0.21.

**Reported, no pass mark.** Mean wetness change for burned sites and their 2021 and
2020 controls; the same test against 2020 controls; the share of pairs where the
control's after-scenes were wetter than the burned site's.

**Known weaknesses.** One cell per site; CHIRPS is a blend of satellite estimates and
few gauges in Darfur; a pentad is coarser than the hours of drying that matter to
radar. A pass would point at rain, not prove it.

**Amendment 9 outcome (22 December 2026).** H9 fails (matched-half AUC 0.23, 0.10 to
0.37). See `critique.md`.

**How the outcomes above should now be read (23 December 2026).** No rule or verdict
changes: the primary test, H7a and H9 fail, H7b passes. But a date-by-date look showed
that the change score follows when each year's rains arrive inside the "after" images, so
the AUC below 0.5 is not evidence that burned villages change less, and H9 does not rule
out rain. See the 23 December entry in `critique.md`.
