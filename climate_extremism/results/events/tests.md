# Conflict-event tests: results (17 December 2026)

This is part 2 of the climate study. It uses fighting recorded by UCDP (the Uppsala
Conflict Data Program, which checks each event by hand) and three open satellite
rainfall records: PERSIANN, CMORPH and CHIRPS. It asks two things. Is fighting recorded
less carefully in dry seasons? And does the rainfall record a study picks change whether
it finds a link between rain and fighting?

The tests are as written in [../../PREREGISTRATION_events.md](../../PREREGISTRATION_events.md), committed before any event in the study areas was read. Nothing was changed after the values were read.

Terms used below:

- **Rain z**: how wet a season was compared with that place's usual, on a standard scale
  (0 is normal, negative is drier).
- **Slope**: how much the outcome changes for each step in rain z.
- **p**: the chance of seeing a slope this large if there were really no link. Small
  (under 0.05) counts as a clear result.
- **95% interval**: the range the true slope most likely falls in. If it includes zero,
  there may be no link.
- **Cell**: a 0.25 degree square on a map grid.

## Question 4: is fighting recorded less well in dry seasons? No sign of it.

64 area-seasons after the onset years, with 10,645 UCDP events (62 and 10,463 for H4b).

*Corrected 23 December 2026. The first version dropped two area-seasons from both tests
because their events had no source counts. That should only matter for H4b, so H4a now uses
all 64, as pre-registered. Its slope was -0.0093 (p 0.80) before. The verdict is the same.*

| Test | Pass mark | Slope on rain z | One-sided p | Passed |
|---|---|---|---|---|
| H4a: share of events located within 25 km | slope > 0, p < 0.05 | -0.0163 | 0.92 | no |
| H4b: mean log number of sources | slope > 0, p < 0.05 | -0.0358 | 0.88 | no |

Both slopes point the other way, weakly: if anything, wetter seasons had slightly less precise, less sourced events. **likely**: in UCDP's curated data, how well an event is located and sourced does not get worse in dry seasons in these five areas. This says nothing about events that were never recorded at all.

H4b has a gap. UCDP's codebook says source counts are complete only from 2014, mostly there for 2013, and patchy before. In these areas almost no event before 2012 has one, so the southern Somalia values for 2008 to 2012 and the Lake Chad value for 2012 rest on a handful of events each. Leaving out seasons before 2013 gives a slope of -0.028 (p 0.85, 57 area-seasons; unplanned check): same verdict.

## Question 5: does the choice of rainfall record change the answer? Yes as pre-registered (5 of 5 areas); after a validation check, clearly in 1 of 5; that one link was retired by Amendment 3 (below).

Method: for each cell and season, the outcome is "was there any precisely located event". Its slope on the cell's rain z is estimated after removing fixed differences between cells and between season-years. The 95% interval comes from resampling cells. A negative slope means drier seasons had more fighting.

| Area | Cells | Share of cell-seasons with an event | PERSIANN | CMORPH | CHIRPS |
|---|---|---|---|---|---|
| Lake Chad | 467 | 0.046 | -0.0110 (-0.0172 to -0.0059) | -0.0073 (-0.0116 to -0.0031) | +0.0009 (-0.0041 to +0.0054) |
| Central and northern Mali | 1245 | 0.010 | -0.0006 (-0.0019 to +0.0006) | +0.0021 (+0.0011 to +0.0034) | +0.0003 (-0.0011 to +0.0017) |
| Liptako border | 319 | 0.021 | -0.0066 (-0.0108 to -0.0024) | -0.0009 (-0.0061 to +0.0038) | +0.0013 (-0.0036 to +0.0062) |
| Southern Somalia | 407 | 0.059 | +0.0079 (+0.0011 to +0.0148) | -0.0040 (-0.0104 to +0.0017) | -0.0046 (-0.0111 to +0.0018) |
| Euphrates and Tigris | 422 | 0.074 | -0.0677 (-0.0828 to -0.0531) | -0.0030 (-0.0097 to +0.0038) | -0.0355 (-0.0451 to -0.0256) |

**H5 passed** (pass mark: the conclusion changes with the record in at least 2 of 5 areas). Read it carefully:

- **overstated, corrected Dec 17 (see the validation section below)**: in every area, which record a study picks decides whether it finds a link between dry seasons and fighting. In Lake Chad two records say drier seasons had more fighting and CHIRPS says no link. In southern Somalia PERSIANN says wetter seasons had more and the other two say no link. Along the Euphrates and Tigris two records find a strong link and CMORPH finds none.
- **likely**: the records never gave clear links in opposite directions. The changes are between a clear link and no clear link, or signs that differ while the interval spans zero.
- **likely**: the intervals are too narrow. Resampling cells ignores that neighbouring cells and nearby years move together, so some of the "clear" links may not be. That makes the sign changes (four of five areas) the sturdier half of the result.
- The three records agree only moderately on how wet a cell's season was: cell-season correlations of 0.38 to 0.75 in the three areas checked (CMORPH and CHIRPS lowest along the Euphrates).

## Validation pass, 17 December 2026 (unplanned check, labelled as such)

The intervals above resample cells only. Resampling season-years too, in the same draw
(`exploratory_Q5_cells_and_seasons_resampled` in tests.json), gives:

| Area | PERSIANN | CMORPH | CHIRPS |
|---|---|---|---|
| Lake Chad | -0.0110 (-0.0282 to +0.0054) | -0.0073 (-0.0227 to +0.0064) | +0.0009 (-0.0149 to +0.0159) |
| Central and northern Mali | -0.0006 (-0.0043 to +0.0034) | +0.0021 (-0.0008 to +0.0054) | +0.0003 (-0.0041 to +0.0048) |
| Liptako border | -0.0066 (-0.0196 to +0.0065) | -0.0009 (-0.0143 to +0.0138) | +0.0013 (-0.0133 to +0.0156) |
| Southern Somalia | +0.0079 (-0.0038 to +0.0240) | -0.0040 (-0.0156 to +0.0068) | -0.0046 (-0.0164 to +0.0067) |
| Euphrates and Tigris | -0.0677 (-0.0952 to -0.0373) | -0.0030 (-0.0190 to +0.0148) | -0.0355 (-0.0671 to -0.0048) |

- **likely**: only along the Euphrates and Tigris does any record find a clear link, and
  there the record decides it (two do, CMORPH does not). In the other four areas no record
  finds a clear link; the records only disagree on the direction of a slope near zero.
- The pre-registered verdict (H5 passed) stands as computed. But the sentence above, "in
  every area, which record a study picks decides whether it finds a link", overstates it.
  The fair reading: in one of five areas the record decides the finding, and in four the
  records point different ways around no clear effect.
- The permutation p-values in Question 4 were 0.80 and 0.88 in the first run, and 0.80
  and 0.88 after a fix that made them repeatable (they had depended on Python's random
  string-hash order; see RETRO.md). Verdicts unchanged.

## Amendment 1, 17 December 2026: the Euphrates link under tougher checks (pre-registered)

The validation pass left one clear link, along the Euphrates and Tigris. It rested on an
unplanned check whose interval still treated neighbouring cells as independent.
Amendment 1 in [PREREGISTRATION_events.md](../../PREREGISTRATION_events.md) fixed three
further checks and a pass mark before they were run (`amendment1_Q5_robustness` in
tests.json). All three resample season-years as well.

Euphrates and Tigris (39 one-degree blocks of 422 cells):

| Check | PERSIANN | CMORPH | CHIRPS |
|---|---|---|---|
| 1. Whole 1 x 1 degree blocks resampled | -0.0677 (-0.1027 to -0.0241) | -0.0030 (-0.0204 to +0.0150) | -0.0355 (-0.0712 to -0.0033) |
| 2. Previous season's rain | -0.0538 (-0.0869 to -0.0116) | -0.0042 (-0.0227 to +0.0136) | -0.0275 (-0.0587 to +0.0029) |
| 3. log(1 + precise events) | -0.0993 (-0.1640 to -0.0426) | -0.0153 (-0.0459 to +0.0145) | -0.0561 (-0.1108 to -0.0069) |

- **Pass mark met** (check 1: PERSIANN and CHIRPS exclude zero, CMORPH includes it).
  The finding stood as "likely" until Amendment 2's placebo check (below) downgraded it
  to unverified. The finding was: along the Euphrates and Tigris, drier seasons by
  PERSIANN or CHIRPS had more precisely located fighting in a cell, and by CMORPH they
  did not. The CHIRPS interval only just clears zero.
- With the previous season's rain the sign is the same in all three records, but only
  PERSIANN's interval excludes zero, so the link is mostly within the same season.
- Counting events instead of any/none gives the same pattern, slightly stronger.
- In the other four areas no record's interval excludes zero under any of the three
  checks (tests.json has every number), so nothing changes there.
- What it is not: evidence that drought drove fighting. Both are measured in the same
  places and seasons. The Islamic State's 2014 to 2017 campaign along the rivers, or
  any seasonal rhythm in fighting or reporting that the season-year adjustment misses,
  could produce it. It is evidence that a study's rainfall record can decide whether it
  finds this link at all.

## Amendment 2, 17 December 2026: placebo checks (pre-registered). The Euphrates link is downgraded to unverified (retired by Amendment 3)

A placebo check is a test that should find nothing if the effect is real. Amendment 2 in
[PREREGISTRATION_events.md](../../PREREGISTRATION_events.md) fixed two placebo checks and
a pass mark before they ran (`amendment2_Q5_placebo` in tests.json).

Euphrates and Tigris:

| Check | PERSIANN | CMORPH | CHIRPS |
|---|---|---|---|
| 1. Next season's rain (cannot cause this season's fighting) | -0.0685 (-0.0980 to -0.0417) | -0.0016 (-0.0182 to +0.0157) | -0.0449 (-0.0723 to -0.0189) |
| 2. Years of rain shuffled as whole maps, two-sided p | 0.000 (none of 1,000 draws as far from zero) | 0.678 | 0.015 |

- **Pass mark not met.** Check 2 passes: the link is not something any reordering of
  years would give. But check 1 fails: next season's rain "predicts" this season's
  fighting as strongly as this season's rain does, for both PERSIANN and CHIRPS. Rain
  cannot act backwards in time. So the slope picks up something that varies across cells
  and years along with the rainfall record, not a season-by-season effect of rain. One
  example: a stretch of dry years by that record coinciding with the 2014 to 2017
  campaign, which the season-year adjustment does not remove because it differs between
  cells.
- **The finding is now unverified**, as Amendment 2 said it would be: along the
  Euphrates and Tigris, PERSIANN and CHIRPS line up with where and when fighting was
  precisely recorded, CMORPH does not, and none of this can be read as rain affecting
  fighting.
- What still stands: which open rainfall record a study uses changes what it finds
  there, and in the other four areas no record shows a link under any check (lead-rain
  intervals and shuffled-year p-values for all areas are in tests.json; smallest
  shuffled p outside the Euphrates is 0.12).

## Amendment 3, 17 December 2026: one decisive retest (pre-registered). The Euphrates link is retired

Amendment 3 in [PREREGISTRATION_events.md](../../PREREGISTRATION_events.md) was written
after looking only at the rainfall (no event data). It fixed one test and its pass mark
before it ran (`amendment3_Q5_decisive` in tests.json). This season's, last season's and
next season's rain go in together. Every cell also gets its own straight-line trend.
1 x 1 degree blocks of cells and season-years are resampled (1,000 draws, seed 0).

Euphrates and Tigris, 422 cells in 39 blocks:

| Record | This season | Previous season | Next season |
|---|---|---|---|
| PERSIANN | -0.0220 (-0.0589 to +0.0182) | -0.0088 (-0.0434 to +0.0379) | -0.0187 (-0.0558 to +0.0155) |
| CMORPH | -0.0026 (-0.0167 to +0.0106) | -0.0087 (-0.0242 to +0.0053) | -0.0012 (-0.0163 to +0.0105) |
| CHIRPS | -0.0023 (-0.0313 to +0.0229) | -0.0004 (-0.0215 to +0.0232) | -0.0078 (-0.0384 to +0.0129) |

- **Pass mark not met, so the link is retired.** Once each cell's own long-run trend is
  removed, this season's rain no longer shows a link in any record (every interval
  includes zero), and it is no larger than next season's. The earlier Euphrates result
  came from cells whose rainfall trended down over 1998 to 2025 by PERSIANN and CHIRPS
  also being where fighting was recorded. It did not come from rain varying season by
  season.
- **The study now reports no rain-fighting link that survives in any of the five
  areas.** As fixed in advance, no other method will be tried to rescue it.
- The other four areas change nothing, as fixed in advance. None shows a this-season
  link in any record. One next-season interval clears zero (Lake Chad, CHIRPS, +0.0115,
  +0.0007 to +0.0262). Counted across the whole table (added 18 Dec 2026, in the
  next work session): 1 of 45 intervals (5 areas, 3 records, this, previous and next
  season) excludes zero, against about 2.25 expected by chance at 95% (1 - 0.95^45 = 0.90
  chance of at least one, treating them as independent, which they are not quite). The
  table as a whole shows no link. (Added 23 Dec 2026: these intervals are cautious. When
  whole years of CMORPH rain were shuffled in the three Sahel areas, 2 to 4% of them
  excluded zero, not 5%, so chance would give about 1 or 2.)
- **No link found is not proof of no link** (added 23 Dec 2026). The this-season ranges
  still allow drier seasons to raise the chance of fighting in a cell by 17 to 87% per
  step in rain z, depending on area and record. Published average effects (2.5 to 14%) fit
  inside every one. What is ruled out is a large effect.
- One detail differs from the wording: the amendment said seasons 1999 to 2024 "so all
  three exist". The Euphrates area's season-years run 1999 to 2025, so its first usable
  season is 2000; the other four areas use 1999 to 2024 exactly.
- What still stands: the choice of open rainfall record changes what a simple
  cell-level study finds (Question 5 as written). That is a reason to report more than
  one record, and to remove cell trends before reading any such link.

## What this does and does not say

- It does not say whether climate drives armed groups. It says the answer a cell-level study gets in these places depends on which open rainfall record it uses, which studies rarely report.
- One event dataset and one simple model. Lags and event counts were checked in Amendment 1 and did not change the picture; temperature was not tried.
