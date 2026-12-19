# Pre-registration: how long after an event did the first free image exist? (19 December 2026)

Written and committed before any event was matched to any scene. Direction 5 in
`ROADMAP.md` ("Next directions from the literature"), item 3 of the 19 December plan.

## Question

For each recorded conflict event, how many days passed between the event and the first
free satellite image of its place? Verification and debunking need an image near the
claimed date; the coverage ledgers count looks per quarter, which says nothing about how
soon after a given event the first look came.

## Data

- Events: UCDP Georeferenced Event Dataset 26.1 (`ged261-csv.zip` from ucdp.uu.se), kept in
  a git-ignored `local/` folder. Only events with `date_start` equal to `date_end` (a single
  day) and `where_prec` 1 or 2 (the place itself, or within 25 km of a known point).
- Images: Microsoft Planetary Computer. Radar: `sentinel-1-grd`, any scene. Optical:
  `sentinel-2-l2a` with scene cloud cover of 30% or less (the ledgers' setting).
- An image counts when its footprint contains the event's point and its day is on or after
  the event's day. Latency is that day minus the event's day. Searches run 120 days past each
  year's end; an event with no image within 120 days is censored at 121 days.

## Places and periods

- Test: Sudan (SDN) and Ukraine (UKR), 2022 to 2025.
- Control: the same two countries, 2019 to 2021 (two Sentinel-1 satellites).
- Exploratory, not tested: Myanmar (MMR), 2019 to 2025.

## Hypotheses

- **H1 (radar).** Median radar latency for Sudan's 2022 to 2025 events is at least three times
  Ukraine's, and the 95% bootstrap interval of the ratio of medians excludes 1 (events
  resampled within each country, 2,000 resamples, seed 1).
- **H2 (optical).** Sudan's median cloud-free optical latency in 2022 to 2025 is no more than
  Ukraine's: the 95% bootstrap interval of the ratio (Sudan over Ukraine) includes or lies below 1.
- **Control expectation (not a test).** In 2019 to 2021 the radar ratio is below 3.

## Decisions fixed now

- Medians, not means, because of censoring. Censored events stay in at 121 days.
- No change to places, periods, precision, cloud limit or horizon after seeing results. Any
  later change is an amendment, dated, with the reason, and the original result reported too.
- Output: per country and year, event count, median and quartiles of latency, share censored.
  No event, place or coordinate is written outside `local/`.
