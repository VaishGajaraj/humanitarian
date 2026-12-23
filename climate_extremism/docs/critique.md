# Self-critique of the first run (17 December 2026)

This page lists where the climate study's results are weakest, and what would fix each
weakness. It was written after the results were in.

## The study

1. **Shared gauges can hide a shared loss.** D and F measure how much two rainfall
   records disagree. But both records are pulled toward products built from rain gauges.
   CMORPH-CDR is adjusted toward the gauge analysis of NOAA's CPC (the US National
   Oceanic and Atmospheric Administration's Climate Prediction Center) over land.
   PERSIANN-CDR is adjusted toward the monthly totals of GPCP (Global Precipitation
   Climatology Project), which use GPCC (Global Precipitation Climatology Centre) gauges.
   The CMORPH-CDR and PERSIANN-CDR adjustments are **confirmed** from NOAA's product
   pages and the Climate Data Guide of UCAR (University Corporation for Atmospheric Research). That GPCP's gauge part is GPCC is **likely**
   (NOAA's GPCP page says only "gauge analyses"). When gauges vanish from an area, both
   records may fall back on satellites alone and get worse in the same direction. So the
   null result says the records did not drift apart, not that both stayed right. Fix:
   compare each record with an independent measure such as soil moisture or vegetation
   greenness (NOAA's NDVI record, a satellite measure of how green plants are, is in a
   reachable open bucket), or with the few gauges that keep reporting.
2. **Five pairs is few.** Each pass mark counts pairs, so one pair moves the verdict.
   The bootstrap (re-running the calculation on resampled data) resamples years, not
   areas, so the uncertainty range is narrower than the true uncertainty across places.
3. **Onset years are labelled likely.** They come from encyclopaedia and research-centre
   summaries, and armed groups rarely take hold in one year. A spread of onsets would
   blur any effect toward zero.
4. **Controls are imperfect.** Senegal and Mauritania stand in for three different
   Sahel areas. Somaliland and Djibouti have no open daily gauges at all, nor does
   southern Iraq, which makes H2 for those pairs a comparison with zero.
5. **The areas are large.** A first-level region (a state or province) is far bigger
   than where a group actually operates, which dilutes any local effect.
6. **H2 counts what NOAA holds, not what exists.** National weather services keep
   gauges that never reach the open archive. A fall in GHCN-Daily days (days of gauge data in NOAA's open daily archive) can be a change
   in what a country sends, not a gauge that stopped.

## The code

- The shared package (`common/`, `hcommon`) now holds periods, grids, safety checks,
  downloading, S3 listing, outlines, gridded reading, event reading, ledger writing and
  statistics. gapwatch imports it and its 47 tests pass unchanged.
- Not yet moved: gapwatch's catalogue transports, adsb_ledger's own grid and quarter
  code, sudan_radar's downloaders. Each still has a private copy of something `hcommon`
  now offers. Moving them is in the roadmap, one project at a time, each with its tests
  run before and after.
- A dropped connection mid-download made six of 56 product-years fail on the first pass.
  `hcommon.http.fetch` now retries that case; the second pass completed every day of
  every year.

## Part 2, the conflict-event tests

1. **Intervals in Question 5 are too narrow.** The bootstrap resamples cells, but
   neighbouring cells share weather and fighting, and years follow each other. Some
   "clear" slopes would lose that status under a spatial or block bootstrap.
   - Checked Dec 17 (unplanned): resampling season-years as well as cells widens every
     interval about two to three times. Only the Euphrates and Tigris area keeps a clear
     link (PERSIANN and CHIRPS; CMORPH none). The sign changes in the other four areas
     are now between slopes none of which is clearly different from zero, so they show
     disagreement, not opposite findings.
   - Amendment 1 (pre-registered, Dec 17) then resampled whole 1 x 1 degree blocks of
     cells with season-years: the Euphrates link held (PERSIANN and CHIRPS still exclude
     zero, CHIRPS only just).
   - Amendment 2's placebo then failed: next season's rain gives the same slope, so the
     link comes from something shared across cells and years, not from rain acting
     season by season. Downgraded to unverified.
   - Amendment 3 (pre-registered) added a straight-line trend for every cell and entered
     last, this and next season's rain together: no record keeps a this-season link, so
     the link is retired.
   - Lesson for any cell-level climate-conflict study here: remove cell trends and run a
     next-season placebo before reading a slope.
2. **One model.** Any precisely located event in a cell-season, regressed linearly on
   same-season rain. Lags and event counts were added in Amendment 1 and changed nothing
   material; temperature is still untried. The point was to show that the record matters
   under the simplest common design, not to find the best design.
3. **Question 4 can only see recorded events.** It found no fall in location precision or
   source counts in dry seasons, but an event that was never reported cannot show up.
   Part 3 (Dec 18) compared UCDP (the Uppsala Conflict Data Program's hand-checked
   record) with GDELT (an automated record coded from news reports): the two follow each other month to month in
   three of five areas, not in southern Somalia, and both show no rain link. Two
   news-fed records can still share the same blind spot.
4. **CHIRPS was read at monthly resolution** and averaged from 0.05 degree. A 0.25 degree
   cell counts only when all 25 small cells have data, which drops coastal cells.

## Added 23 December 2026 (fresh re-review)

1. **The gauge story was half wrong.** The Euphrates and Tigris fall came in 2006, eight
   years before the onset there. A before-and-after average hid the date. Lesson: look at
   the yearly numbers before calling a change "after onset".
2. **Two and six stations.** The gauge counts rest on two stations (Euphrates and Tigris)
   and six (central and northern Mali). They describe those stations, not a region's
   gauges.
3. **The main interval ignored the shared comparison area.** With years drawn once for all
   pairs it widens from about 0.075 to about 0.09 either side. The verdict is the same.
4. **"No link" was read too strongly.** The tests could only have caught large effects.
   The pages now say so.
