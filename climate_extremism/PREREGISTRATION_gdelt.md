# Pre-registration, part 3: a curated and an automated event record

Written on 17 December 2026 (UTC), before any GDELT event row was downloaded or read.
Only the GDELT file-size list and one sample file from 1 January 2019 (to confirm its 58
columns) were opened, and no row from the study box was looked at.

## Why

Every event test so far used one dataset, UCDP GED 26.1, which is curated by hand from
news and NGO reports. Its coverage limits are shared by everything built on it. GDELT is
the largest open event record that is coded by machine from news, with no human check. If
the two agree on when and where fighting happened in the five study areas, the earlier
"no rain link" verdicts gain a second, independent footing. If they disagree, the
disagreement itself is the finding: it says how far an automated record can stand in for
a curated one in these places. Hammond and Weidmann (2014) found GDELT's correlation with
hand-coded data mediocre and its local geography biased; this test asks the same question
for these five areas and a later period.

## Data

- **GDELT 1.0 Event Database**, daily export files, 1 November 2013 to 31 December 2024
  (data.gdeltproject.org/events). Leetaru, K. and Schrodt, P. (2013), "GDELT: Global data
  on events, location, and tone, 1979-2012", International Studies Association annual
  convention. Terms (gdeltproject.org/about.html, read 17 Dec 2026): "available for
  unlimited and unrestricted use"; any use must cite the GDELT Project and link to its site.
- **UCDP GED 26.1**, as in part 2 (already downloaded; identical file, checked by hash).
- **Rainfall**: PERSIANN-CDR, CMORPH-CDR and CHIRPS v3 seasonal z-scores, exactly as in
  part 2 and Amendment 3.

The raw GDELT rows stay in the git-ignored `local/` folder. Only counts per area and month,
and per 0.25 degree cell and season, are kept in results, as for UCDP.

## Which GDELT rows count

Fixed now, in this order:

1. **Fighting**: CAMEO root codes 18 (assault), 19 (fight) and 20 (unconventional mass
   violence), the codes closest to UCDP's organised-violence events.
2. **Placed at a town or landmark**: action location type 4 (world city or landmark) or 3
   (US city). Country-level and province-level locations are dropped, as UCDP where_prec
   3 to 5 are dropped in the cell tests.
3. **Not old news**: the event date (SQLDATE) is no more than 30 days before the day the
   row was added (DATEADDED); older dates are mostly articles recalling past events.
4. **One per place, day and kind**: rows are collapsed to one event per (event date,
   location feature id, root code), because GDELT records the same event once per article
   cluster. This is the count used everywhere below.

UCDP events count when where_prec is 1 or 2 (place known to within 25 km), as in Q5.
Both records are placed in the same Natural Earth regions as before.

## G1: does GDELT track UCDP over time?

- Unit: area and calendar month, November 2013 to December 2024 (134 months), the five
  treated areas.
- Each series is log(1 + events) with its own straight-line trend removed by least squares.
- Statistic: Spearman correlation of the two detrended series, per area.
- Interval: 95%, 1,000 draws (seed 0), moving blocks of 12 consecutive months resampled
  (circular), so autocorrelation within a year is kept.
- **Pass mark**: correlation at least 0.30 with an interval whose lower end is above zero,
  in at least 4 of the 5 areas. Then GDELT is said to "track UCDP month to month" there.
  Fewer than 4: "GDELT does not reliably track UCDP in these areas".

## G2: where does GDELT put events? (described, not tested)

For each area: the share of each record's events that fall at its single most common
location (GDELT: location feature id; UCDP: coordinates rounded to 0.01 degree), and the
number of 0.25 degree cells with at least one event over the whole period. This checks the
capital-and-big-town pull reported by Hammond and Weidmann (2014). No pass mark.

## G3: does the automated record show a rain link?

Amendment 3's model, unchanged except for the outcome and the years:

- Outcome: any GDELT event (as counted above) in the 0.25 degree cell-season.
- Regressors entered together: this season's, the previous season's and the next season's
  rain z, seasons 2014 to 2024.
- Cell, season-year and per-cell straight-line trend effects, removed by alternating
  projections to 1e-10.
- 95% intervals, 1,000 draws (seed 0), 1 x 1 degree blocks and season-years resampled.
- Every area and all three records are reported.

**Pass mark (per area)**: for both PERSIANN and CHIRPS, this season's interval is wholly
below zero and next season's interval includes zero. An area that passes is reported as
"a rain link in GDELT only, unverified", never as a climate finding, because the volume of
news coverage can itself follow the seasons. Prediction stated now: no area passes, as with
UCDP.

**Counting chance hits.** G3 gives 45 intervals (5 areas, 3 records, 3 seasons). At 95%,
about 2 are expected to exclude zero by chance alone. The report gives the number that do,
next to that expectation, and no single interval outside the pass mark is called a finding.

## Known weaknesses, stated in advance

- GDELT's geocoder places events at the town named in the article, which in these areas is
  often a regional capital; G2 measures this but the cell tests cannot undo it.
- English-language and international news dominate GDELT 1.0; local-language reporting is
  thin. The comparison is between two news-fed records, not against ground truth.
- The dedup rule in step 4 can merge two real events on one day in one town, and leaves
  apart one event reported with two root codes.
- 2013 to 2024 is after every onset, so nothing here says anything about before and after.
- No other filter, threshold or period will be tried if these results look odd; any change
  will be a dated amendment written before it is run.
