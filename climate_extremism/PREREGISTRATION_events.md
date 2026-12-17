# Pre-registration, part 2: the conflict-event tests

Written on 17 December 2026, after the hosts for UCDP and CHIRPS were allowed and
before any event in the study areas or any CHIRPS value was read. What had been read by
then: the UCDP GED 26.1 file's column names and row count (417,968 events), and the
layout (not the values) of one CHIRPS v3 monthly file. The area-by-season rainfall
anomalies from part 1 (`results/area_years.csv`) were already known; no event data had
been joined to them.

Areas, seasons, onset years and the rainfall standardisation are those of
[PREREGISTRATION.md](PREREGISTRATION.md). Only the five treated areas are used: the
control areas have too few events for these questions.

## Data

- **Events:** UCDP Georeferenced Event Dataset (GED) version 26.1, all three types of
  violence, from ucdp.uu.se.
- **Rainfall:** PERSIANN-CDR and CMORPH-CDR as in part 1, plus CHIRPS v3.0 monthly
  (Climate Hazards Center, UC Santa Barbara), averaged from 0.05 to 0.25 degree blocks
  that line up with the shared grid. A CHIRPS cell-season is usable when every month of
  the season is present in all 25 small cells; z is computed per cell as in part 1
  (at least 10 usable seasons, positive spread).
- **Placing events:** an event belongs to an area if its point lies inside the area's
  outline and its location precision (`where_prec`) is 1 to 4. It belongs to a season if
  its `date_start` month is one of the season's months (season named by the year of its
  last month, as in part 1).

## Question 4: is fighting recorded less well in dry seasons?

Unit: treated area x season year, years after the onset year only (onset + 1 to 2025),
keeping area-seasons with at least 10 events.

- **P**, precision: the share of the area-season's events located to the place itself
  or within 25 km (`where_prec` 1 or 2).
- **S**, sources: the mean of log(`number_of_sources`) over events with at least one
  source.
- **R**, rain: the area-season's mean z, averaged over PERSIANN and CMORPH
  ((mean_z_persiann + mean_z_cmorph) / 2 in `results/area_years.csv`).

Estimate: the slope of P on R, and of S on R, with area fixed effects (each variable
demeaned within area, then least squares). p-value: share of 5,000 permutations
(R shuffled within each area, seed 0) with a slope at least as large as observed
(one-sided, since the expectation is that drier seasons are recorded worse).

- **H4a (pass mark):** slope of P on R > 0 with p < 0.05.
- **H4b (pass mark):** slope of S on R > 0 with p < 0.05.

## Question 5: does the choice of rainfall record change the climate-conflict answer?

Unit: 0.25 degree cell x season year, all years 1998 to 2025, cells centred in each
treated area, keeping cell-seasons where all three records have a z.

- Outcome: 1 if at least one event with `where_prec` 1 or 2 whose point lies in the cell
  started in that season's months, else 0.
- For each area and each record (PERSIANN, CMORPH, CHIRPS): the slope of the outcome on
  the cell's z, with cell and season-year fixed effects (two-way demeaning on the
  common, balanced sample), and a 95% interval from 1,000 bootstrap draws of cells
  (seed 0).
- An area's conclusion **changes with the record** if the three slopes do not all have
  the same sign, or if at least one record's interval excludes zero while another's
  includes it.
- **H5 (pass mark):** the conclusion changes with the record in at least 2 of the 5
  areas.

## Known weaknesses, stated in advance

- UCDP GED is curated from news and NGO reports, so Question 4 measures recording in
  that dataset, not on the ground. Dry seasons may also change where and how fighting
  happens, which would change precision for reasons other than recording.
- Question 5's outcome (any precisely located event in a cell-season) is common in
  some areas and rare in others, and a linear slope on a 0/1 outcome is a simple
  choice, kept for transparency.
- CHIRPS blends station data and is not independent of the other two records.

## Amendments

### Amendment 1 (17 December 2026, written before any of these checks was run)

The validation pass found that Question 5's intervals were too narrow when only cells
were resampled; with season-years resampled too, a clear link remained only in the
Euphrates/Tigris area (PERSIANN and CHIRPS, not CMORPH). That claim now rests on an
unplanned check, and its interval still treats neighbouring cells as independent. Three
robustness checks, fixed here before running, decide whether it stands:

1. **Spatial blocks:** resample 1 x 1 degree blocks of cells (16 cells of 0.25 degree,
   blocks aligned to whole degrees) together with season-years, 1,000 draws, seed 0.
2. **Lag:** the same slope with the previous season's z (each cell's season k outcome on
   its season k-1 z), cells and season-years resampled, so a link from dry seasons to
   later fighting is not missed.
3. **Counts:** outcome log(1 + number of precise events) in the cell-season instead of
   any/none, cells and season-years resampled.

**Pass mark for "the record decides the link along the Euphrates/Tigris":** under check
1, the PERSIANN and CHIRPS intervals both exclude zero and the CMORPH interval includes
it. If not, the headline becomes "no record shows a clear link in any area". Checks 2 and
3 are reported for all five areas but do not change the pass mark; they only say whether
the sign holds. H5 as written (Question 5 above) is not changed.

### Amendment 2 (17 December 2026, written before either check was run)

Amendment 1's checks all resample season-years one at a time and use rain from the same
or the previous season. A link could still come from a few bad years that line up with
the 2014 to 2017 campaign along the rivers by chance, or from a slow trend shared by rain
and fighting. Two placebo checks, using rain that cannot have caused the fighting, are
fixed here before running, for all five areas and all three records:

1. **Next season's rain:** each cell's season k outcome on its season k+1 z (cells and
   season-years resampled, 1,000 draws, seed 0, as in Amendment 1). Next season's rain
   cannot cause this season's fighting.
2. **Shuffled years:** 1,000 draws (seed 0) that reorder the season-years of the rain
   while keeping each year's map whole (the same reordering for every cell), then refit
   the two-way slope. p is the share of draws with a slope at least as far from zero as
   the observed one (two-sided).

**Pass mark for "the Euphrates/Tigris link is not a placebo artefact":** for both
PERSIANN and CHIRPS, check 1's interval includes zero and check 2's p is below 0.05. If
either fails for either record, the headline adds "it does not survive a placebo check"
and the finding is downgraded from likely to unverified. Results for the other four
areas are reported but change nothing.

### Amendment 3 (17 December 2026, written before the event data was read for it)

Amendment 2 found that next season's rain shows the Euphrates/Tigris link as strongly as
this season's rain, so the link was marked unverified. Before writing this amendment,
only the rainfall was examined (no event data), to see why:

- **Persistence is too weak to explain it.** After removing cell and season-year means,
  a cell's z in one season correlates with its z in the next at only +0.09 (PERSIANN),
  +0.17 (CMORPH) and +0.07 (CHIRPS) along the Euphrates and Tigris. With correlations
  that small, this season's rain cannot make next season's rain look as strong as itself.
- **Slow, cell-by-cell trends are large in PERSIANN.** Straight-line trends that differ
  between cells explain 23% of PERSIANN's remaining variation there (CHIRPS 9%, CMORPH
  5%). If cells that dried by that record over 1998 to 2025 are also where fighting was
  recorded in the 2014 to 2017 years, any season's rain, past or future, would show the
  link. That is the leading explanation and is what this test is built to remove.

One decisive test, fixed here, for the Euphrates/Tigris area and all three records (the
other four areas are reported but change nothing):

- Outcome as in Question 5 (any precisely located event in the cell-season).
- Regressors entered together: this season's z, the previous season's z and the next
  season's z, for seasons 1999 to 2024 (so all three exist).
- Fixed effects: cell, season-year, and a separate straight-line trend for every cell
  (removed by alternating projections until the change is below 1e-10).
- 95% intervals from 1,000 draws (seed 0) resampling whole 1 x 1 degree blocks of cells
  and season-years, as in Amendment 1.

**Pass mark.** For both PERSIANN and CHIRPS: this season's coefficient is negative with
an interval that excludes zero, and next season's coefficient has an interval that
includes zero. If met, the link is marked **supported, with caveats** (one area, one
event dataset, depends on the rainfall record, says nothing about why). If not, the link
is **retired**: the study then reports no rain-fighting link that survives in any of the
five areas. No other specification will be tried to rescue it.

