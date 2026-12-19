# How long after an event did the first free image exist? (19 December 2026)

Pre-registered in `../../docs/preregistration_latency.md` (commit a297e26, made before any
event was matched to any scene). Built with `gapwatch/scripts/latency.py` and
`gapwatch.latency`.

For every single-day UCDP event (GED 26.1) placed at the spot or within 25 km, in Sudan,
Ukraine, Myanmar and the Philippines from 2019 to 2025: days from the event to the first Sentinel-1 radar
scene, and to the first Sentinel-2 scene at 30% cloud or less, whose footprint holds the
event's point, on or after its day. Microsoft Planetary Computer, read 19 December 2026.
An event with no image within 120 days counts as 121 days. Tables: `latency.csv` (per
country, year and sensor) and `tests.json` (the pre-registered tests).

## What it shows

**From 2022 to 2025, more than half of Sudan's recorded single-day events (53% of 1,411)
had no free radar image of their place within 120 days; in 2024 it was 88%. In Ukraine the
median wait was 2 days.** [confirmed for this archive and these events]

- H1 passed: Sudan's median radar wait (121 days, the cap) is 60 times Ukraine's (2 days),
  interval 60.5 to 60.5. The ratio is a floor, because Sudan's median sits at the cap.
- H2 passed: free optical did not have this gap. Sudan's median wait for a cloud-free
  Sentinel-2 image was 2 days, a third of Ukraine's 6 (interval 0.33 to 0.5).
- The control expectation failed: before the gap, in 2019 to 2021, Sudan already waited
  6 days for radar against Ukraine's 1 (ratio 6, interval 5 to 7), so radar was always
  thinner over Sudan; the 2022 to 2024 loss made a slow record into an absent one.
- By year, Sudan's median radar wait was 6 days in 2019 to 2021, the 121-day cap in 2022,
  2023 and 2024, and 9 days in 2025.

**Myanmar (exploratory, not tested) never had the gap.** Its median radar wait was 2 to 5
days in every year from 2019 to 2025, and its cloud-free optical wait 4 to 6 days, with up
to 9% of 2025's events getting no clear image within 120 days.
[confirmed for this archive]

**The Philippines (exploratory, added 19 December 2026) shows the opposite pattern to Sudan:
radar is the reliable free sensor and optical the slow one.** The median radar wait was 2 to
4.5 days in every year from 2019 to 2025; the median wait for a cloud-free Sentinel-2 image
was 8 to 37 days, with 12% of 2022's events getting none within 120 days.
[confirmed for this archive]

## What it does not show

- **Recorded events only.** UCDP records what reached its sources; places nobody reported
  from are missing, which runs toward undercounting the gap.
- **One archive.** NASA's copy (ASF) cannot be reached here; on land the two agreed in
  1,115 of 1,116 crisis country-quarters.
- **Free sensors only.** Commercial imagery was available to those who could pay or were
  given it; that is the point of the comparison, not a flaw.
- **A footprint holding the point is not a usable image of the event.** Cloud is limited by
  the scene's own cloud cover, not at the point; radar may not show the damage at all
  (`../../../sudan_radar/`).
- **Coarse outlines** (Natural Earth 110m) decide which events count; a few coastal events
  fall outside them (Ukraine 2022: 4,275 of 4,313 kept).

## Rerun

```
python gapwatch/scripts/latency.py --events local/ucdp/GEDEvent_v26_1.csv --areas SDN,UKR,MMR,PHL \
    --from-year 2019 --to-year 2025 --local gapwatch/local --out gapwatch/local/latency
```

Download `ged261-csv.zip` from ucdp.uu.se into the local folder first. Scene lists are
cached per country, sensor and year; the optical lists take about eight minutes a
country-year the first time.
