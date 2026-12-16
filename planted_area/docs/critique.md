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
   the open question that decides this signal (unverified; no source found yet).
3. *Together they do better on direction* (85% of areas inside a field mask) *but
   understate the size of a change.* The mean error of the estimated change was 0.15
   to 0.17 of an area's pixels, larger than for either signal alone, because a
   threshold fixed on the reference season shrinks the estimates toward it. A real
   run should report direction and correlation first, and size with a warning.
4. *Too kind in the usual ways.* No terrain, no misregistration, no trees on field
   edges, rain that starts on one date per area, crops that all grow the same curve,
   and a field mask that is perfectly right. Real numbers will be worse.

**What to do next.** Find agronomy sources on field preparation in western Sudan
before trusting the sowing dip. Write a pre-registration before real data, as in
`sudan_radar/`. First real test: pre-war seasons (2017 to 2022) against FAO's
estimates, where the answer is known, before any war season.
