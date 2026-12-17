# Conflict-event tests: results (17 December 2026)

Tests as written in [../../PREREGISTRATION_events.md](../../PREREGISTRATION_events.md), committed before any event in the study areas was read. Nothing was changed after the values were read.

## Question 4: is fighting recorded less well in dry seasons? No sign of it.

62 area-seasons after the onset years, with 10,463 UCDP events.

| Test | Pass mark | Slope on rain z | One-sided p | Passed |
|---|---|---|---|---|
| H4a: share of events located within 25 km | slope > 0, p < 0.05 | -0.0093 | 0.80 | no |
| H4b: mean log number of sources | slope > 0, p < 0.05 | -0.0358 | 0.88 | no |

Both slopes point the other way, weakly: if anything, wetter seasons had slightly less precise, less sourced events. **likely**: in UCDP's curated data, how well an event is located and sourced does not get worse in dry seasons in these five areas. This says nothing about events that were never recorded at all.

## Question 5: does the choice of rainfall record change the answer? Yes as pre-registered (5 of 5 areas); after a validation check, clearly in 1 of 5.

Slope of "any precisely located event in a 0.25 degree cell that season" on the cell's rain z, with cell and season-year fixed effects, 95% interval from resampling cells. A negative slope means drier seasons had more fighting.

| Area | Cells | Share of cell-seasons with an event | PERSIANN | CMORPH | CHIRPS |
|---|---|---|---|---|---|
| Lake Chad | 467 | 0.046 | -0.0110 (-0.0172 to -0.0059) | -0.0073 (-0.0116 to -0.0031) | +0.0009 (-0.0041 to +0.0054) |
| Central and northern Mali | 1245 | 0.010 | -0.0006 (-0.0019 to +0.0006) | +0.0021 (+0.0011 to +0.0034) | +0.0003 (-0.0011 to +0.0017) |
| Liptako border | 319 | 0.021 | -0.0066 (-0.0108 to -0.0024) | -0.0009 (-0.0061 to +0.0038) | +0.0013 (-0.0036 to +0.0062) |
| Southern Somalia | 407 | 0.059 | +0.0079 (+0.0011 to +0.0148) | -0.0040 (-0.0104 to +0.0017) | -0.0046 (-0.0111 to +0.0018) |
| Euphrates and Tigris | 422 | 0.074 | -0.0677 (-0.0828 to -0.0531) | -0.0030 (-0.0097 to +0.0038) | -0.0355 (-0.0451 to -0.0256) |

**H5 passed** (pass mark: the conclusion changes with the record in at least 2 of 5 areas). Read it carefully:

- **overstated, corrected Dec 17 (see the validation section below)**: in every area, which record a study picks decides whether it finds a link between dry seasons and fighting. In Lake Chad two records say drier seasons had more fighting and CHIRPS says no link; in southern Somalia PERSIANN says wetter seasons had more and the other two say no link; along the Euphrates and Tigris two records find a strong link and CMORPH finds none.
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
- The pre-registered verdict (H5 passed) stands as computed, but the sentence "in every
  area, which record a study picks decides whether it finds a link" above overstates it.
  The fair reading is: in one of five areas the record decides the finding, and in four
  the records point different ways around no clear effect.
- The permutation p-values in Question 4 were 0.80 and 0.88 in the first run and 0.80
  and 0.88 after a fix that made them repeatable (they had depended on Python's random
  string-hash order; see RETRO.md). Verdicts unchanged.

## What this does and does not say

- It does not say whether climate drives armed groups. It says the answer a cell-level study gets in these places depends on which open rainfall record it uses, which studies rarely report.
- Rainfall from one record, one event dataset, one simple model. Other choices (lags, temperature, event counts rather than any event) could move the result either way.
