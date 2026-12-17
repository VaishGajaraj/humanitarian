# Pre-registered tests: results (first run, 17 December 2026)

All three pre-registered tests failed. The two satellite rainfall records did not
disagree more after armed groups took hold than in the control areas. Tests as written
in [../PREREGISTRATION.md](../PREREGISTRATION.md); nothing was changed after the values
were read.

| Test | Pass mark | Result | Passed |
|---|---|---|---|
| H1: disagreement D | D rises in at least 4 of 5 pairs, and the 95% interval of the mean change is above 0 | rises in 3 of 5; mean change +0.000 (95% interval -0.073 to +0.078) | no |
| H2: open gauge days | log(1 + gauge-days) falls in at least 4 of 5 pairs | falls in 3 of 5 | no |
| H3: dry-season flags F | as H1, for F | rises in 1 of 5; mean change -0.043 (95% interval -0.115 to +0.028) | no |

Exploratory (not a test): rank correlation between gauge-days and D across all area-seasons: -0.16.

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

D averaged about 0.7 in every area, the gap expected when the two records' season
totals correlate at roughly 0.6 cell by cell. The interval on the mean change, about
0.07 either side of zero, rules out (as **likely**, with five pairs only) a rise in
disagreement of more than about a tenth of that level. A small loss of agreement could
still be there.

## What the gauge column shows (exploratory, not part of a passed test)

- **confirmed** in the open archive: GHCN-Daily rain-gauge days in central and northern
  Mali fell from about 165 a season before 2012 to about 38 after, reaching zero in the
  last seasons; in the Euphrates and Tigris area from about 69 before 2014 to about 5
  after. The Sahel controls kept roughly the same count.
- **likely**: H2 failed anyway because gauge-days rose in the Lake Chad and Liptako
  areas, and because the two controls outside the Sahel (Somaliland and Djibouti;
  southern Iraq) have no open daily gauge data at all since 1998, so those pairs only
  compare the treated area with zero.
- **unverified**: why the Mali and Euphrates gauges stopped. Conflict is one
  explanation; changes in which stations a country sends to NOAA is another. This study
  does not tell them apart.

## What this does and does not say

- It does not say whether climate drives armed groups; it was not built to.
- It says the two open satellite rainfall records that climate-conflict studies use did
  not drift apart where armed groups took hold. That is some comfort for those studies.
- **likely**: it cannot see a loss both records share. Both are corrected with gauge-based
  products (CMORPH-CDR with NOAA CPC's gauge analysis, PERSIANN-CDR with GPCP, which
  uses GPCC gauges). If the same gauges vanish from both, the records could get worse
  together without disagreeing more. See [../docs/critique.md](../docs/critique.md).
