# Pre-registered tests: results (first run, 17 December 2026)

This page gives the results of the three tests written down in advance for part 1 of the
climate study. The question: after armed groups take hold of an area, do two open
satellite rainfall records start to disagree, and does the open rain-gauge record thin
out?

All three tests failed. The two satellite rainfall records did not disagree more after
armed groups took hold than in the control areas. The tests are as written in
[../PREREGISTRATION.md](../PREREGISTRATION.md); nothing was changed after the values
were read.

Terms used below:

- **D**: how far apart the two records' season totals are (on the same scale), averaged
  over an area's grid cells. Higher means they agree less.
- **F**: the share of cells where one record calls a season dry and the other does not.
- **Gauge-days**: days of rain-gauge data in the open GHCN-Daily archive (Global
  Historical Climatology Network, daily).
- **95% interval**: the range the true value most likely falls in. If it includes zero,
  the change could be no change at all.

| Test | Pass mark | Result | Passed |
|---|---|---|---|
| H1: disagreement D | D rises in at least 4 of 5 pairs, and the 95% interval of the mean change is above 0 | rises in 3 of 5; mean change +0.000 (95% interval -0.073 to +0.078) | no |
| H2: open gauge days | log(1 + gauge-days) falls in at least 4 of 5 pairs | falls in 3 of 5 | no |
| H3: dry-season flags F | as H1, for F | rises in 1 of 5; mean change -0.043 (95% interval -0.115 to +0.028) | no |

Exploratory (not a test): rank correlation between gauge-days and D across all
area-seasons: -0.16. (A rank correlation runs from -1 to 1; near 0 means little
connection.)

## By pair

Changes are treated minus control, after the onset year against before (the onset year itself is left out).

| Pair | Years before / after | Change in D | Change in F | Change in log gauge-days | Gauge-days per season in the treated area, before / after |
|---|---|---|---|---|---|
| Lake Chad (2009) | 1998-2008 / 2010-2025 | +0.046 | -0.010 | +0.19 | 97 / 120 |
| Central and northern Mali (2012) | 1998-2011 / 2013-2025 | -0.020 | -0.132 | -1.81 | 165 / 38 |
| Liptako border (2015) | 1998-2014 / 2016-2025 | -0.083 | -0.125 | +0.25 | 175 / 194 |
| Southern Somalia (2007) | 1998-2006 / 2008-2025 | +0.009 | +0.119 | -1.28 | 18 / 8 |
| Euphrates and Tigris (2014) | 1999-2013 / 2015-2025 | +0.050 | -0.068 | -1.96 | 69 / 5 |

## How big a change the test could have seen

*Rewritten 23 December 2026. Numbers from `climex detectable`
([detectable.json](detectable.json)), which reads only the committed table. No verdict
changed.*

A test that finds nothing only means something if it could have found something.

- **How big D is to begin with.** D averages 0.57 (southern Somalia) to 0.85 (Somaliland
  and Djibouti), and 0.68 over the five areas where armed groups took hold. A D of 0.68 is
  what you get when the two records' season totals have a correlation of about 0.64, cell
  by cell (1 would be perfect agreement).
- **The interval is wider than the pre-registered one.** Three of the five pairs share one
  comparison area. The pre-registered interval (-0.073 to +0.078) treats them as unrelated,
  which makes it too narrow. Drawing the same calendar years for every pair gives -0.093 to
  +0.090. H1 fails either way.
- **What would have been caught.** If D had really risen by 0.15 in every area (correlation
  down from about 0.64 to 0.46), H1 would have passed about 9 times in 10. For a rise of
  0.10 (correlation 0.53), about 6 in 10. For 0.05, about 1 in 4. So a large loss of
  agreement is ruled out (**likely**, five pairs only), and a small one is not.

## What the gauge column shows (exploratory, not part of a passed test)

*Corrected 23 December 2026: the first version read the Euphrates and Tigris fall as
happening after 2014. The yearly counts show it happened in 2006.*

- **confirmed** in the open archive: GHCN-Daily rain-gauge days in central and northern
  Mali fell from about 165 a season before 2012 to about 38 after. The fall is sudden: 188 in 2011, 50 in 2012. It comes from six stations. It is
  not a fall across Mali: of 18 stations in the whole country, 13 kept sending rain reports
  after 2012, and all five that stopped are in the centre and north (counted 26 December
  2026). Five of them stopped sending both rain and
  temperature readings in 2012 (two sent some temperature readings in 2014 and 2015, and two from 2024). The sixth kept going, and its rain reports
  ended after 2023. The Sahel comparison area had no such fall.
- **confirmed**: in the Euphrates and Tigris area the average was about 69 before 2014 and
  about 5 after, but the fall came in 2006, eight years before the Islamic State took hold:
  about 131 a season in 1999 to 2005, about 14 in 2006 to 2013. It comes from two stations,
  and both kept sending temperature readings after their rain reports dried up. So this fall
  is not a sign of the group's arrival.
- **likely**: H2 failed for two reasons. Gauge-days rose in the Lake Chad and
  Liptako areas. And the two controls outside the Sahel (Somaliland and Djibouti;
  southern Iraq) have no open daily gauge data at all since 1998, so those pairs only
  compare the treated area with zero.
- **unverified**: why the Mali stations went silent. The timing fits the armed takeover of
  the north, but a change in which stations a country sends to NOAA (the US National
  Oceanic and Atmospheric Administration, which runs the archive) could look the same. This
  study does not tell them apart.

## What this does and does not say

- It does not say whether climate drives armed groups; it was not built to.
- It says the two open satellite rainfall records that climate-conflict studies use did
  not drift far apart where armed groups took hold. That is some comfort for those studies.
- **likely**: it cannot see a loss both records share. Both are corrected with
  gauge-based products (CMORPH-CDR with NOAA CPC's gauge analysis, PERSIANN-CDR with
  GPCP, which uses GPCC gauges). CPC is NOAA's Climate Prediction Center; GPCP is the
  Global Precipitation Climatology Project; GPCC is the Global Precipitation Climatology
  Centre. If the same gauges vanish from both, the records could get worse together
  without disagreeing more. See [../docs/critique.md](../docs/critique.md).
