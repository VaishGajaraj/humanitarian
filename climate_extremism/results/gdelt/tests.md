# GDELT against UCDP: results (18 December 2026)

This is part 3 of the climate study. It compares two records of fighting. GDELT (Global
Database of Events, Language, and Tone) is built automatically by software that reads
news reports. UCDP (the Uppsala Conflict Data Program) is checked by hand. If the
automated record matches the hand-checked one, people can use it where the hand-checked
one is slow or missing.

The tests are as written in [../../PREREGISTRATION_gdelt.md](../../PREREGISTRATION_gdelt.md), committed (26200d8) before any GDELT event was read. Nothing was changed after the values were read. Code: `climex gdelt` at commit cd16163; settings and sources in [provenance.json](provenance.json).

**In one line:** GDELT follows UCDP's hand-checked record month to month in three of the five areas and not at all in southern Somalia, so the pre-registered tracking test failed. GDELT shows no rain-fighting link in any area either, as predicted.

## Data

- GDELT 1.0 daily event exports, 1 November 2013 to 30 January 2025 (dates added), 4,109 days requested. 6 days are missing from GDELT's own archive (the download returns "not found"): 23, 24 and 25 January 2014, 19 March 2014, 10 November 2022 and 23 March 2023. No other download failed.
- Kept: events with CAMEO (Conflict and Mediation Event Observations, GDELT's event codebook) root codes 18 (assault), 19 (fight) and 20 (mass violence); located to a town or landmark (geo type 3 or 4); event date no more than 30 days before the date GDELT added it; one row per (date, place, root code). 7,869,335 rows passed the filters in the study box; 1,307,145 remain after removing repeats; 129,582 fall in the five treated areas.
- UCDP GED 26.1 (Georeferenced Event Dataset), events located to the exact place or within 25 km (where_prec 1 or 2): 166,538 in the window, 19,903 in the treated areas.
- Rainfall: the same PERSIANN-CDR, CMORPH-CDR and CHIRPS v3 seasonal values as part 2 (three open satellite rainfall records).

GDELT is cited as the pre-registration requires: the GDELT Project, https://www.gdeltproject.org/.

## G1: does GDELT follow UCDP month to month? Not reliably (3 of 5 areas; 4 needed).

Method: Spearman correlation (a score from -1 to 1 of how well two series rise and fall together) of monthly event counts, taken as logs, with each series' straight-line trend removed; 134 months. The 95% interval comes from resampling 12-month blocks (1,000 draws, seed 0). Pass mark per area: correlation at least 0.30 and the interval above zero.

| Area | GDELT events | UCDP events | Correlation (95% interval) | Tracks |
|---|---|---|---|---|
| Lake Chad | 39,487 | 3,624 | 0.42 (0.17 to 0.61) | yes |
| Central and northern Mali | 6,679 | 1,437 | 0.28 (0.06 to 0.46) | no, below 0.30 |
| Liptako border | 4,443 | 804 | 0.45 (0.21 to 0.60) | yes |
| Southern Somalia | 24,147 | 3,014 | 0.01 (-0.17 to 0.25) | no |
| Euphrates and Tigris | 54,826 | 11,024 | 0.65 (0.45 to 0.76) | yes |

**Failed** as pre-registered. **likely**: GDELT can stand in for UCDP's month-to-month ups and downs along the Euphrates and Tigris, around Lake Chad and on the Liptako border. It cannot in southern Somalia, where the two records move independently. In Mali it tracks only weakly: the interval clears zero, but the estimate is under the bar set in advance. GDELT counts are 5 to 11 times UCDP's everywhere, so its levels are not comparable, only its ups and downs.

## G2: does GDELT pile events onto a few places? Described only, as pre-registered.

| Area | Share of events at the single busiest place, GDELT | UCDP | Grid cells with any event, GDELT | UCDP |
|---|---|---|---|---|
| Lake Chad | 0.136 | 0.041 | 251 | 178 |
| Central and northern Mali | 0.230 | 0.025 | 167 | 253 |
| Liptako border | 0.102 | 0.039 | 137 | 130 |
| Southern Somalia | 0.275 | 0.315 | 210 | 186 |
| Euphrates and Tigris | 0.093 | 0.087 | 239 | 182 |

In Mali almost a quarter of GDELT's events sit at one place, against 2.5% of UCDP's, and GDELT reaches fewer cells. In Lake Chad and Liptako, GDELT also leans on one place about three times as hard. This fits Hammond and Weidmann (2014), who found GDELT's local geography biased towards capitals and big towns. In southern Somalia both records are concentrated to a similar degree, so concentration does not explain why the two series disagree there (**unverified**; the cause is not tested here). No place names or positions are published: these are shares and counts per area only.

## G3: does GDELT show a link between rain and fighting? No, in any area (prediction held).

Method: the decisive model from Amendment 3 of part 2. It puts this, previous and next season's rain in together; removes fixed differences between cells and between season-years; gives each cell its own straight-line trend; and resamples 1x1 degree blocks of cells plus season-years (1,000 draws). The outcome is GDELT's "any event in the cell that season", seasons 2014 to 2024. Pass mark per area: the this-season interval wholly below zero for both PERSIANN and CHIRPS, with the next-season interval including zero.

| Area | Cells | PERSIANN, this season | CMORPH | CHIRPS |
|---|---|---|---|---|
| Lake Chad | 467 | +0.006 (-0.029 to +0.040) | +0.002 (-0.014 to +0.021) | +0.011 (-0.006 to +0.032) |
| Central and northern Mali | 1245 | +0.000 (-0.009 to +0.007) | -0.001 (-0.006 to +0.003) | -0.000 (-0.008 to +0.006) |
| Liptako border | 319 | +0.003 (-0.029 to +0.028) | -0.007 (-0.033 to +0.022) | +0.003 (-0.024 to +0.028) |
| Southern Somalia | 407 | -0.000 (-0.027 to +0.029) | +0.003 (-0.024 to +0.026) | -0.000 (-0.028 to +0.026) |
| Euphrates and Tigris | 422 | +0.016 (-0.030 to +0.074) | -0.006 (-0.024 to +0.017) | +0.003 (-0.029 to +0.035) |

No area passes. Of all 45 intervals (5 areas, 3 records, this, previous and next season), **0 exclude zero**, against about 2.25 expected by chance at 95%. (Added 23 Dec 2026: the intervals are cautious, so chance would give fewer, about 1 or 2.) **likely**: once slow rainfall trends are removed, neither event record shows a season-to-season rain-fighting link in these five areas. Small effects could still be hidden: GDELT's ranges allow a rise of 3 to 41% in the chance of an event per step of dryness. This is a check on the measuring stick, not new evidence about climate and conflict. Two records with a shared blind spot (fighting nobody reports) would agree too.

## What this changes

- The study's answer to "is there a rain link" no longer rests on UCDP alone; GDELT shows none either.
- GDELT is not a safe stand-in for UCDP in southern Somalia, and is weak in Mali. Anyone using GDELT for those areas should check it against hand-coded data first.
- Shared parts added: `hcommon.gdelt` (download, filter and read GDELT daily files for any region and event type), and `hcommon.stats.detrend`, `moving_block_indexes` and `block_bootstrap_corr` (correlation between two monthly series, with uncertainty from resampling blocks of months). Both work for other questions.

## Known weaknesses (stated in advance in the pre-registration, plus one found in the run)

- GDELT's geocoder (the software that turns place names into positions) places events at the town named in the article, often a regional capital. G2 measures this, but the cell tests cannot undo it.
- English-language and international news dominate GDELT 1.0; local-language reporting is thin. This compares two news-fed records, not either against what really happened on the ground.
- Removing repeats by (date, place, root code) can merge two real events on one day in one town, and keeps apart one event reported with two root codes.
- 2013 to 2024 is after every onset, so nothing here speaks to before and after.
- Found in the run: six days missing from GDELT's archive are counted as zero events (six of about 4,100 days).
