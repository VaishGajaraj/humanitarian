# Reading ESA's radar plans ahead of time (17 December 2026)

The European Space Agency (ESA) publishes, a few weeks ahead, where each of its free
Sentinel-1 radar satellites plans to take pictures. If we can read those plans, we can
see a coverage gap coming instead of finding it years later. This folder checks whether the
plans match what was later imaged, and reads the plan for the coming weeks.

For each Sentinel-1 satellite, ESA publishes a rolling series of acquisition plans. These
are KML files (a common map file format) that list every planned "datatake" (one planned
stretch of imaging) for about the next three weeks, with its mode, time, orbit and ground
outline. `gapwatch plan` reads them and counts planned passes per country on the same grid
and with the same rule as the ledgers, so a planned window and an imaged one compare like
for like. With `--check` it also searches the archive (Microsoft Planetary Computer) for
the same window.

The plan files stay in the `local/` folder, which git ignores. Only per-country counts are
here.

## Does the plan say what the archive later shows? (November 2026)

**In 50 countries, the share of land the plan left without a pass in November 2026 was
within 2.2 points of what the archive later held, and within 0.5 points in 49 of them.**
[confirmed for this archive and these 50 countries]

- The one larger gap is North Korea: the plan left 26% of its land without a pass, and the
  archive shows 24%.
- The median country (the one in the middle) got the same number of passes as planned.
  The range runs from 11% fewer to 28% more (Colombia 61 planned, 78 imaged).
- Every scene in the archive came from Sentinel-1C or Sentinel-1D. The plans page lists no
  Sentinel-1A plan after 30 June 2026, and the archive held no Sentinel-1A scene over these
  50 countries in November. [confirmed for these two sources; why is unverified]

Table: `check_2026_11.csv` (per country: grid squares, share with no pass in the plan and
in the archive, passes in each).

## The coming weeks (17 December 2026 to 3 January 2027)

**The plans published so far leave about 1.2% of the world's land outside Antarctica
without a pass in these 18 days.** [likely: a forecast, read from ESA's plans]

North Korea stands out at 19% of its land with no planned pass. China (6%), Colombia (6%)
and Panama (6%) are next. Sudan, Chad, South Sudan, Ukraine and the other crisis countries
the ledgers follow are fully planned. Table: `forecast_2026-12-17_2027-01-03.csv`. Two or three small places are in
it twice, under two codes (SSD and SDS, for example), so do not add its rows up; the code no
longer does this.

**Plans move (checked 23 December 2026).** Counting ESA's files again with separate code gave
the same November result, and the 15 and 16 December files give the table above exactly for the five countries
compared (North Korea, China, Colombia, Panama, Argentina). But
Sentinel-1D's next file, published on 17 December, added passes. With it, North Korea drops
from 19% to 9% of its land without a planned pass and China from 6% to 2%; Colombia stays at
6%. So read a forecast as "as planned on that day". [confirmed]

## What a plan cannot tell you

The plans page also still lists one older plan: Sentinel-1B, 14 January to 3 February
2022, with 1,673 datatakes. But Sentinel-1B had stopped imaging on 23 December 2021, and
the world ledger holds no Sentinel-1B scene anywhere in the first quarter of 2022. So a
plan says what ESA means to image, not what a failing satellite will deliver. The 2022 to
2025 gap began as exactly that kind of failure. [confirmed: the plan and the ledger]

The page keeps only this one plan from 2022 to 2025, so whether the long gap was planned,
and where, still cannot be read from it.

## How to rerun

```
gapwatch plan --plans local/plans --from 2026-12-17 --to 2027-01-03 --local local --out local/plans/fc
gapwatch plan --plans local/plans --from 2026-11-01 --to 2026-11-30 --check --areas SDN,TCD,PRK --local local --out local/plans/check
```

The plan files come from ESA's Sentinel-1 acquisition plans page on
sentinels.copernicus.eu. Save them as `.kml` in `local/plans`. Where a satellite's newest
plan ends before the window does, or no file covers part of the window, `meta.json` says so
(`window_not_covered_by_plans`).
