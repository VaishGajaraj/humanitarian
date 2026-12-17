# Did the fire satellites flag the burned villages? (result, 17 December 2026)

The test was fixed in `preregistration_fire.md` and merged before any fire data for the
sites was read. This page reports what `scripts/fire_check.py summary` printed, and
nothing per site.

## Headline

**About half of the confirmed burned villages carried a VIIRS fire flag within 1 km
during their window, and the misses were not caused by cloud** [confirmed for this
product and these 55 villages]. In North Darfur, 23 of the 41 villages Yale HRL confirmed
burned between 31 March and 12 June 2024 had a flag (56%), against 18 of 164 discs of the
same size 5 km away (11%) and 4 of the same 41 places over the same weeks of 2025 (10%).
For the 14 Kutum villages burned 2 to 12 October 2024, 8 had a flag (57%), against 7 of 56
shifted discs (12%) and 1 of 14 a year later (7%). The burned villages beat the shifted
discs in both sets (one-sided Fisher exact test: p < 0.001 for North Darfur, p = 0.001
for Kutum).

My prediction before looking was that fewer than half would carry a flag. That was wrong:
slightly more than half did.

## The numbers

| Set | Discs | With a flag, any confidence (7 to 9) | Nominal or high only (8 to 9) | Clear looks, median (range) | Cloudy looks, median (range) |
|---|---|---|---|---|---|
| North Darfur, burned | 41 | 23 (56%) | 19 (46%) | 281 (37 to 409) | 11 (0 to 19) |
| North Darfur, shifted 5 km | 164 | 18 (11%) | 16 (10%) | 281 (36 to 412) | 11 (0 to 22) |
| North Darfur, same weeks 2025 | 41 | 4 (10%) | 4 (10%) | 310 (53 to 444) | 6 (0 to 12) |
| Kutum, burned | 14 | 8 (57%) | 7 (50%) | 42 (38 to 45) | 4 (2 to 7) |
| Kutum, shifted 5 km | 56 | 7 (12%) | 3 (5%) | 41 (38 to 44) | 4 (1 to 8) |
| Kutum, same weeks 2025 | 14 | 1 (7%) | 1 (7%) | 48 (47 to 50) | 0 (0 to 1) |

A look is one overpass of S-NPP or NOAA-20, day or night. Clear means at least one pixel
within 1 km was classed clear land or fire; cloudy means every such pixel was cloud.
Windows start on 22 February 2024 at the earliest, the first day of this product on AWS,
which shortens two North Darfur windows that the source starts in November 2023. No site
was dropped, and no granule failed to download. The search read 35,192 granule headers
and used 1,193 matching granules across the two satellites.

## What else the run showed (exploratory, not pre-registered)

- A flagged village was usually flagged once. In North Darfur the median flagged village
  had a flag on 1 overpass (range 1 to 4) out of about 280 clear ones; in Kutum the median
  was 2 (range 1 to 4).
- Most flags came by day: 35 of 41 flagged overpasses in North Darfur and 14 of 16 in
  Kutum.
- The missed villages were seen clear as often as the flagged ones: median 281 clear
  looks in North Darfur, and at least 37 for every one of them. Cloud cannot explain the
  misses in these windows [confirmed for this product]. Fires too small or too short to
  coincide with an overpass are the likely reason [likely].

## What this does and does not show

- It measures NOAA's Enterprise Active Fire product (v1r2). NASA FIRMS, which
  investigators use, serves NASA's own VIIRS 375 m product, a related but different
  algorithm, so its rate may differ [likely].
- A flag near a village is "a fire flag within 1 km". This test does not show that the
  flag came from the attack rather than a cooking fire, a field burn or a neighbouring
  village; the shifted discs and the 2025 weeks say how often that happens by chance (about
  one in ten over a window of this length).
- 2025 was also a war year in North Darfur, so the placebo year is not a quiet year.
- For a monitor, the practical reading is that a missing fire flag says little about
  whether a village burned: in these sets a confirmed burning had no flag 43 to 44% of the
  time, while seen clear hundreds of times.

Rerun: `python3 sudan_radar/scripts/fire_check.py scan` (needs the private footprints in
`sudan_radar/local/`), then `summary`.
