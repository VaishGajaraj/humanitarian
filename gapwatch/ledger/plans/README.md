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
Tested below, and already wrong for North Korea and China.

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

## The forecast tested after nine days: wrong for North Korea and China (26 December 2026)

Nine of the 18 days are over (17 to 25 December), so the forecast can be checked against the pictures that
were taken. The same two plan files gave the same forecast in all 176 countries. Then every scene of those nine days
in the live archive was laid over it (`scripts/forecast_test.py`, `forecast_test_2026-12-25.csv`).

**For North Korea and China the forecast failed.** It said 51 of North Korea's 271 squares would get no
pass by 3 January. After nine days, 27 of the 51 already had one. In China it was 624 of 1,009.
[confirmed for this archive]

- **Elsewhere it has mostly held so far.** In Colombia 4 of the 103 squares have been seen, in Panama 1 of 9. Worldwide,
  31% of the squares it called empty already have a pass, and 6 in 10 of those are in China.
- **Why it failed.** ESA published a new plan for Sentinel-1D on 17 December, the day the window opened, with more
  passes over both countries. A forecast from a plan is only good until the next plan.
- **Plans also promise pictures that never come.** On 18 December, 29 of Sentinel-1D's 86 planned stretches have no
  picture in the archive. By 25 December, 13% of India's squares and 17% of Burkina Faso's had missed a pass they were due and
  had no other. We don't know why. They may still be seen before 3 January. [confirmed for this archive; the reason is
  unverified]

So this method can say what ESA meant to do. It has not shown that it can warn of a gap in a country whose plan is still
changing. The last nine days are not tested yet.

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
python gapwatch/scripts/forecast_test.py --plans local/plans_17dec --from 2026-12-17 --to 2027-01-03 \
    --until 2026-12-25 --outlines local/ne_110m_admin_0_countries.geojson --out forecast_test.csv
gapwatch plan --plans local/plans --from 2026-11-01 --to 2026-11-30 --check --areas SDN,TCD,PRK --local local --out local/plans/check
```

The forecast came from two plan files: Sentinel-1C's of 16 December and Sentinel-1D's of 15 December. The
plan files come from ESA's Sentinel-1 acquisition plans page on
sentinels.copernicus.eu. Save them as `.kml` in `local/plans`. Where a satellite's newest
plan ends before the window does, or no file covers part of the window, `meta.json` says so
(`window_not_covered_by_plans`).
