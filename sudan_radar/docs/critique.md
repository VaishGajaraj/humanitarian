# Critique log

An honest running account of what is weak in this study, written as the work goes.
Newest first. Each entry says what was found, how much it matters, and what was done.

## 16 December 2026: the harder simulation

**What changed.** `simulate_village_run.py` now writes simulated scenes to disk and runs
the real scoring path on them. Villages vary: thatched huts barely brighter than the
ground, brick and tin ones much brighter, burns of 10% to 100% of the footprint, and
some control villages with ordinary change (building, clearing). Rain raises ground
backscatter and lowers coherence across the scene after rainy-season events.

**What 40 simulated sites per class showed** (seed 2026; numbers describe the
simulation, not Sudan):

| Signal | Score | Dry AUC | Rainy AUC | Rainy detection | Rainy false alarms |
|---|---|---|---|---|---|
| C-band backscatter | pre-registered | 0.99 | 0.86 | 0.10 | 0.00 |
| C-band backscatter | ring-corrected | 0.99 | 0.86 | 0.00 | 0.00 |
| L-band coherence | pre-registered | 1.00 | 0.97 | 1.00 | 0.60 |
| L-band coherence | ring-corrected | 1.00 | 0.99 | 0.70 | 0.05 |

**Problems found.**

1. *The coherence threshold fails in the rain.* Most rainy-season controls pass 0.30
   because the whole scene decorrelates. Fixed as far as the pre-registration allows:
   amendment 1 adds the ring-corrected score as an exploratory second number.
2. *The ring correction's success is partly built in.* The simulation makes rain
   uniform across the scene, which is exactly what the ring correction assumes. Real
   rain is not uniform: farmland around a village greens up while the compound
   inside stays bare, so the ring can change more than the village. And when
   neighbouring villages were burned in the same attack, the ring holds real damage
   and the correction subtracts it. Expect it to do worse on real data. Not fixed;
   the real run will show it.
3. *The backscatter threshold of 3.0 is too strict for short stacks.* With 4 scenes
   before and 3 after, the Welch t-statistic has few degrees of freedom, and the 75th
   percentile of the footprint rarely clears 3.0 even when the AUC is high. Detection
   rates at 3.0 will understate what backscatter can do. The threshold stays as
   pre-registered; this is written down now so the real result is read with it in
   mind. A threshold that scales with stack length is a candidate for a later,
   dated amendment made before real scores exist, not after.
4. *Thatched villages are the hard case for backscatter, and they are most of rural
   Darfur.* In the simulation the burned villages that backscatter missed had
   buildings averaging 0.12 in brightness, against 0.18 for those it caught; the
   median score rises from 1.8 for the dimmest third to 3.0 for the brightest.
   Burning a tukul removes little radar contrast. Coherence misses do not depend on
   brightness: they are the villages with only a small part burned (a third of the
   footprint on average, against two thirds for hits). That is the strongest argument
   for L-band coherence, which responds to any disturbance of the surface, not only to
   lost walls. Checked against the simulation's private truth file
   (`local/sim/truth.json`).
5. *Still optimistic.* The simulation has no layover or radar shadow, no
   co-registration error, no change of look angle between scenes, no grazing animals
   or seasonal fires, and speckle that follows the textbook. Real AUCs will be lower.

**What this means for an investigator.** If the real run looks like this, L-band
coherence with a local background would be the signal to use in the rainy season,
and radar could flag candidate sites for optical review, never confirm a burning on
its own.
