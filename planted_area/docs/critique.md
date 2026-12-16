# Critique log

Newest first. What is weak, how much it matters, what was done.

## 16 December 2026: first simulated seasons

**What was built.** Two signals (season variation of VH backscatter, as in NISAR's
cropland algorithm, and a coherence dip at sowing), a rank-average of both, and an
evaluation that calibrates on a reference season and checks whether estimated
planted share tracks the true change in a later one. All tested on simulated
seasons.

**What the simulation showed** (20 areas; numbers describe the simulation):

1. *Season variation ranks pixels well but tracks change badly.* Pixel AUC 0.87, yet
   the estimated change in planted share pointed the right way in only 55% to 65% of
   areas. The cause is grass: when the whole area greens more in one year, more
   fallow land passes the threshold. With grass made almost flat, the same signal got
   the direction right in 90% of areas. So a wet year could hide a collapse in
   planting. This is the paper's grassland weakness, and in a famine analysis it is
   the one that matters.
2. *The sowing dip is only as good as the ploughing.* With every field ploughed it is
   perfect (AUC 1.0); with half the fields hand-sown, 0.79; with nine in ten, 0.62.
   The perfect case is circular: the simulation sets the ploughed pair's coherence
   to 0.12, which is exactly what the signal looks for. How Darfur's smallholders
   prepare fields, and whether it disturbs the soil enough for radar to notice, is
   the open question that decides this signal (answered in entry 5: mostly not
   ploughed).
3. *Together they do better on direction* (85% of areas inside a field mask) *but
   understate the size of a change.* The mean error of the estimated change was 0.15
   to 0.17 of an area's pixels, larger than for either signal alone, because a
   threshold fixed on the reference season shrinks the estimates toward it. A real
   run should report direction and correlation first, and size with a warning.
4. *Too kind in the usual ways.* No terrain, no misregistration, no trees on field
   edges, rain that starts on one date per area, crops that all grow the same curve,
   and a field mask that is perfectly right. Real numbers will be worse.

5. *Darfur's fields are mostly not ploughed (16 Dec).* The World Bank's 1979 Sudan
   Agricultural Sector Survey (Annex 5, the traditional sector) says traditional
   cultivation "is done by hand tools" and "sowing is done by a 'seluka', which is a
   wooden stick with a slightly curved, flattened and pointed end" [confirmed for
   1979]. A 1973 photo archive from South Darfur (University of Bergen, *Darfur
   Before*) shows sorghum sown the same way, "making holes in the ground with the
   stick". The recent split is in FAO's November 2023 rapid assessment of the summer
   season: North, South and East Darfur list millions of hectares of traditional
   rain-fed farming and no semi-mechanized area, while South Kordofan lists more
   semi-mechanized (tractor) area than traditional, and North Kordofan about 640,000
   hectares of it [confirmed for that table]. That nearly all of Darfur's farmland is
   still hand-sown is likely, not confirmed: the 1979 description is old, and ox
   ploughs and tractors have spread in places. In the simulation, nine fields in ten
   hand-sown already pulls the sowing dip down to 0.62. So the sowing dip is a signal
   for Kordofan's and the east's semi-mechanized schemes, not for Darfur. For Darfur
   the season-variation signal has to stand alone, with its grassland weakness, or
   another signal is needed (for example the growth of the crop canopy late in the
   season, which a hand-sown field still has). Sources: World Bank report 1836a-SU
   (quoted from an OCR copy), https://documents1.worldbank.org/curated/en/135651468121770261/pdf/multi0page.pdf;
   https://ubdarfur.w.uib.no/tag/gidad/; FAO, *The Sudan: Rapid assessment on the
   summer season agricultural performance*, November 2023, Table 4,
   https://www.fao.org/3/cc8960en/cc8960en.pdf.

**What to do next.** Split the test by farming system: the sowing dip only where
FAO lists semi-mechanized area, the season-variation signal everywhere. Write a pre-registration before real data, as in
`sudan_radar/`. First real test: pre-war seasons (2017 to 2022) against FAO's
estimates, where the answer is known, before any war season.

## 16 December 2026: the first real test

6. **The season signal passed its registered test and still failed the real question.**
   Hypothesis 2 scored 7 of 10, exactly the pass mark, but a rule that knew only the
   year scored 9 of 10, and shrubland, grassland and bare ground in the same squares
   moved with cropland in all 10 state-years by about the same amount. The registered
   bar was too low: it should have been set against the year-only baseline, not a fixed
   70%, and amendment 1 saw the problem but kept the bar. Lesson for every later test
   here: name the dumbest baseline that could pass and register the bar above it.
   What survives is an exploratory hint: cropland minus unsown land tracked FAO's
   direction in 8 of 10 pairs, with differences of 0.01 to 0.05 and no error bar. That
   is the kind of after-the-fact pattern the village study already warned about (its
   0.3 dB hint). Resampling squares then showed only three of the ten differences
   clear of noise, all 2021 falls: the hint is the year again. Dropped, not
   pre-registered.
7. **The ground truth is shakier than it looked.** FAO's 2019 and 2020 mission reports
   give different Darfur figures for 2019/20; the 2020 report's figures equal the 2019
   report's 2018/19 figures exactly. Directions held, so the score did not move, but any
   magnitude test on these tables needs both versions side by side.
8. **The cropland map undercounts Darfur's fields.** North Darfur yielded 31 squares of
   at least 30% WorldCover cropland in 3,000 random draws, South Darfur needed 1,768
   draws for 40. A one-year map of small hand-sown fields in grassland misses many; the
   squares that pass are the most obvious farmland, not a sample of all of it.
