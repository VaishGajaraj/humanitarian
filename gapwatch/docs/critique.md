# gapwatch critique

## 16 December 2026: first version, and a backtest on Sudan in 2023

**Does it find the gap it was built for?** Yes. Run as if on 30 June 2023 (window
2 April to 30 June, compared with the same weeks of 2022 and 2021), it flags:

| Country | Radar: share below 3 looks | Radar median looks (2023 / 2022 / 2021) | Flags |
|---|---|---|---|
| Sudan | 83% | 0 / 0 / 7 | RADAR_DARK, RADAR_DROP |
| Chad | 47% | 6 / 6 / 8 | RADAR_DARK |
| South Sudan | 31% | 7 / 6 / 9 | RADAR_DARK |
| Mali | 0% | 7 / 7 / 7 | none |

Run as if on 30 September 2023 (the rainy season), Sudan is 82% dark on radar again.
The same flags would have appeared in a run in mid-2022, before the war: the 2022
figures match 2023.

**What it found that I had wrong.** Free optical imagery never left Sudan. Sentinel-2
scenes under 30% cloud reached at least 3 clear days in 100% of Sudan's cells in
April to June 2023 and 98% in July to September. The radar-gap draft said that what
anyone could check for free "stopped at Sudan's edges". That was wrong; corrected in
the draft and `RETRO.md`. The accurate claim is narrower: the free *all-weather*
record stopped.

**Weaknesses, in order of how much they matter.**

1. *Persistent gaps lose the drop flag (fixed in the schedule).* By 2024, both baselines (2023, 2022) are
   dark too, so Sudan would show RADAR_DARK without RADAR_DROP. That is correct as far
   as it goes, but a reader may miss that the gap is years old. The scheduled
   run now adds 2021, the last year with two Sentinel-1 satellites, as a fixed
   reference, so a long gap keeps its drop flag.
2. *Cloud is judged per tile.* Optical coverage is overstated, most in the tropics and
   rainy seasons. Fix: use the scene-classification layer per cell; expensive, so
   only for flagged countries.
3. *One catalogue.* Planetary Computer only. Add ASF for radar.
4. *Country shares hide strips.* Chad's dark area was its eastern side, next to
   Sudan, where the refugees went. A country-wide share does not say where. A
   per-province breakdown (admin 1, still coarse and safe) would.
5. *Speed.* About 3 minutes per country with three windows; a full run is about two
   hours. Fine monthly; too slow to explore. Caching catalogue answers by window
   would cut reruns to seconds.
6. *Priority weights are a judgement.* Stake times dark share, with radar-only gaps at
   a quarter. Defensible, not derived. The report shows the parts, so a reader can
   re-weight.

**Safety check.** The report holds country codes, shares, counts and provenance; a
test fails if any key named like a shape or coordinate appears. Outlines stay in the
git-ignored `local/` folder.
