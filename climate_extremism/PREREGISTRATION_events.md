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

None yet.
