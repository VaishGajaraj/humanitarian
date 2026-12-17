# Pre-registration: can the open rainfall record see drought where armed groups fight?

*Written 17 December 2026, before any rainfall or rain-gauge value for these areas was
read. The only data file opened before this was one day of each rainfall product, to
learn its layout. Amendments, if any, are added at the end with a date; nothing above
them is edited after the first count.*

## Why this question

Claims that climate stress drives extremist violence (Lake Chad and Boko Haram, the
central Sahel, al-Shabaab and Somalia's droughts, the Islamic State and Syria's drought)
rest on rainfall and drought records for the very places where the fighting is. The
literature on these claims is contested (`research/literature.md`). One thing it rarely
checks is the measuring instrument: rain gauges stop reporting when a state loses a
region, and satellite rainfall products are tied back to gauges. If the open rainfall
record degrades where armed groups take hold, then drought there is measured worst
exactly where the question is asked. This is the repository's thesis
(`MANIFESTO.md`: count what could be seen) applied to the climate record.

This study does not test whether climate causes extremist violence. It tests whether
the open instruments agree with each other, and whether the gauges behind them kept
reporting, before and after armed groups took hold, against similar areas where they
did not.

## Data (all public, no account)

- **PERSIANN-CDR** daily rainfall, 0.25 degrees, NOAA Climate Data Record, AWS Open
  Data bucket `noaa-cdr-precip-persiann-pds`. Infrared-based, bias-adjusted to GPCP's
  monthly gauge-satellite product.
- **CMORPH-CDR** daily rainfall, 0.25 degrees, bucket `noaa-cdr-precip-cmorph-pds`
  (`data/daily/0.25deg/`). Microwave-based, bias-corrected against CPC's gauge
  analysis over land.
- **GHCN-Daily**, bucket `noaa-ghcn-pds`: station list, inventory and per-station
  files; the PRCP element only. GHCN-Daily is the public subset of the world's gauges;
  national services and GPCC hold more. It is used here as a measure of open,
  publicly reported gauges, not of every gauge.
- **Natural Earth** 10 m first-level regions (GitHub), for area outlines. Outlines stay
  in a git-ignored cache.

Years: seasons wholly within 1 January 1998 (CMORPH-CDR's first day) to 31 December
2025.

## Areas and onsets (fixed in `src/climex/study.py`)

| Treated area | Control | Onset year | Groups | Season |
|---|---|---|---|---|
| Lake Chad basin (Borno, Yobe, Adamawa, Diffa, Extrême-Nord, Lac) | Senegal river valley and southern Mauritania | 2009 | Boko Haram, later ISWAP | June to September |
| Northern and central Mali (Mopti, Timbuktu, Gao, Kidal) | same | 2012 | MNLA, Ansar Dine, AQIM, MUJAO, later JNIM and ISGS | June to September |
| Burkina Faso's Oudalan, Séno, Soum, Yagha, Loroum; Niger's Tillabéri, Tahoua | same | 2015 | Ansarul Islam, JNIM, ISGS | June to September |
| South and central Somalia (ten regions) | Somaliland and Djibouti | 2007 | al-Shabaab | April to June plus October to December |
| Eastern Syria (Raqqa, Deir ez-Zor, Hasakah) and north-west Iraq (Ninawa, Anbar, Salahuddin) | Southern Iraq (Basra, Dhi Qar, Maysan, Muthanna) | 2014 | Islamic State | November to April |

Onset years are the years sustained violence by these groups is widely reported to
begin: the July 2009 Boko Haram uprising; the January 2012 rebellion in northern
Mali; the first jihadist attacks in Burkina Faso's north in 2015; al-Shabaab's
insurgency after Ethiopia's intervention of December 2006; the Islamic State's seizure
of Raqqa (January 2014) and Mosul (June 2014). [likely; from search results, not read
in full: Wikipedia's "2009 Boko Haram uprising", CTC West Point's "Ansaroul Islam"
profile, the Council on Foreign Relations' al-Shabaab backgrounder] The onset year is
left out of both periods. Before = seasons up to onset minus 1; after = seasons from
onset plus 1.

> **Validation note, 17 December 2026 (added after the results; the test is unchanged).**
> The CTC Sentinel profile of Ansaroul Islam (Nsaibia and Weiss, March 2018), read in
> full, dates the group's first attack to Nassoumbou on 16 December 2016 and calls
> that the start of the insurgency in northern Burkina Faso. The 2015 events it lists
> are a kidnapping at the Tambao mine (April 2015) and an attack at Samorogouan in the
> west (October 2015) by a predecessor group. So 2015 is weakly supported as the
> Liptako onset and Ansaroul Islam did not exist until 2016. An unplanned recheck
> with onset 2016 left every part 1 test and Question 4 unchanged (VALIDATION.md).
> Raqqa (January 2014), Mosul (June 2014) and the southern Mauritania AQIM attacks of
> 2005 to 2011 have no source cited here; they are widely reported but unverified in
> this file.

Controls were chosen for a similar climate and no sustained insurgency in the period,
not for being peaceful: southern Mauritania saw AQIM attacks between 2005 and 2011,
mostly outside these regions, and southern Iraq saw violence that was not territorial
control. Three treated areas share one control, so their results are not independent.

## Measures

For each area and season year:

1. **Disagreement (D).** For each product and each 0.25 degree cell whose centre lies
   in the area, the season total (mm). A cell-season counts only if both products have
   values on at least 90% of its days. Each product's season totals are turned into a
   standardised anomaly z for that cell, against that product's own mean and standard
   deviation over all season years of the study. D is the mean over cells of
   |z(PERSIANN) - z(CMORPH)|. Higher D means the two records agree less about whether
   that season was wet or dry.
2. **Drought-flag disagreement (F).** A cell-season is flagged dry by a product when
   its z is below -0.84 (about the driest fifth). F is the share of cells flagged by
   exactly one of the two products.
3. **Open gauge-days (G).** The number of station-days with a PRCP value in GHCN-Daily
   from stations inside the area, in the season's months.

## Hypotheses and pass marks

All tests are difference in differences: (treated after - treated before) - (control
after - control before), on yearly values.

- **H1 (primary).** The two rainfall records agree less after onset in treated areas
  than in controls: DiD of D is above 0 in at least 4 of the 5 pairs, **and** the mean
  of the 5 DiDs is above 0 with a 95% bootstrap interval (2,000 draws, years resampled
  within each period of each pair, seed 0) that excludes 0.
- **H2.** Open gauge-days fall more in treated areas: DiD of log(1 + G) is below 0 in at
  least 4 of the 5 pairs.
- **H3 (secondary).** Same as H1 with F in place of D.
- **Exploratory, not a test.** Rank correlation between G and D across all area-years,
  and plots of D and G by year. Any pattern found here is a lead for a new
  pre-registration, not a finding.

What a pass would mean: after armed groups took hold, the open record of whether a
season was dry became less consistent in those areas than in similar areas, so a
drought claim there rests on weaker ground than the same claim elsewhere. What a fail
would mean: on this measure, the open rainfall record held up as well in these areas
as in the controls. Neither result says whether drought drives violence.

## Known weaknesses, stated before counting

- Both products are adjusted with gauge analyses, so losing gauges may hurt both the
  same way and leave their agreement unchanged. A fail of H1 with a pass of H2 would
  point there.
- Satellite inputs change over 28 years (sensors added and lost). These changes are
  global, so the control should absorb most of them, but not changes that differ by
  latitude band.
- Five pairs, one control shared by three. The pass marks are counts and an interval,
  not a model; they are coarse on purpose.
- The onset years are approximate, and violence spread within each area over years.

## Publication

Per-area, per-year numbers only (`results/`). No cell values, no coordinates, no event
locations. Code: `src/climex/`. Every number reruns from public data with
`climex run`.

## Amendments

(none yet)
