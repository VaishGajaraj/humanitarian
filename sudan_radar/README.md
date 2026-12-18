# Can free radar see a burned village in rural Sudan?

Groups such as Yale's Humanitarian Research Lab and the Centre for Information
Resilience already document burned villages in Sudan, using optical imagery and
satellite heat detections. Both kinds of sensor go blind under cloud and smoke, and
Sudan's rainy season runs from June to September. Radar sees through both.

Nobody has published a test of whether free radar (Sentinel-1 C-band, NISAR L-band)
can detect burned mud and thatch villages in rural Sudan. Existing open radar damage
tools were validated on cities in Ukraine, Gaza, Syria and Iraq. This project runs
that test. See [the novelty check](../research/2026-12-15-sudan-radar-novelty-check.md)
for who does what today.

This is a **validation study, not a tracker.** It scores radar against burnings that
established monitors have already confirmed and published. It does not hunt for new
sites.

## The question, precisely

For settlements a monitor reported as burned, and nearby settlements with no reported
damage over the same dates:

1. Does a radar change score separate the two groups? (AUC, detection rate, false
   alarm rate)
2. Does it still work in the rainy season, when optical and thermal coverage is worst?
3. Is L-band (NISAR) better or worse than C-band (Sentinel-1) on this ground?

A clear "no" is a useful result too. It tells the monitors not to spend effort here.

## Signals tested

| Signal | Sensor | Why it might work |
|---|---|---|
| Backscatter change (pixel-wise Welch t-test, after the open PWTT method) | Sentinel-1 GRD, NISAR GCOV | Burned roofs and collapsed walls change how radar scatters |
| Coherence drop between pairs spanning the event | Sentinel-1 InSAR, NISAR GUNW | Arid ground is coherent and stable; disturbance breaks coherence |

Both live in `src/sudan_radar/change.py` and take plain `(time, rows, cols)` arrays.

## Data sources

| Data | Access | Notes |
|---|---|---|
| Sentinel-1 | Free (Copernicus Data Space, ASF) | Coverage of Sudan was patchy 2022 to 2025 after Sentinel-1B failed; check per event |
| NISAR L-band | Free via ASF, needs a NASA Earthdata login | Public data start with acquisitions from 17 June 2026, so only events after that can be tested |
| Ground truth | Published reports, listed in `data/sources.csv` | Report-level only; no coordinates in this repo |

## Guardrails

These are enforced in code, not just written down.

- **No precise locations in the repository.** Public tables name a state or locality
  only. Footprints for the validation live in `local/aois.geojson`, which is
  git-ignored, and `load_local_aois` refuses to read footprints from anywhere else.
- **Check before every commit:** `python sudan_radar/scripts/check_public_safe.py`
  scans tracked files for coordinate pairs, geometries and map links.
- **Every claim is labelled** confirmed, likely or unverified (`ClaimLabel`).
- **Radar shows change, not cause.** Public wording is "radar change consistent with
  destruction detected; cause not determined". Seasonal and farm fires look similar.
- **Only aggregate results are shared.** `public_summary` gives counts and rates, drops
  event ids, and withholds any group with fewer than five sites per class.
- **No new detections are published.** If a run flags a site no monitor has reported,
  it goes privately to an established monitor first, never to a public post.

## Layout

```
data/sources.csv          published reports used as ground truth (no coordinates)
data/events_yale_hrl_2024.csv
                          41 communities Yale HRL's Mar 2026 report found burned
                          31 Mar to 12 Jun 2024 (burned structures), by id only
src/sudan_radar/
  guardrails.py           location scanner, claim labels, safe wording
  events.py               ground-truth event schema; private footprint loader
  change.py               backscatter t-test, coherence drop, footprint scores
  validate.py             AUC and rates, split by season; public summary
  search.py               ASF SearchAPI client (stdlib only), per-track stack planning
  pc_rtc.py               Sentinel-1 RTC search on Planetary Computer (no account needed)
  loaders.py              GeoTIFF, NISAR GCOV and GSLC-pair readers onto one grid per footprint
                          (NISAR reading itself comes from understory-core, the Understory repo)
docs/preregistration.md   hypotheses and settings fixed before any real data
scripts/check_public_safe.py
scripts/coverage_probe.py scenes per region and month, from private outlines
scripts/plan_run.py       which events have usable before/after stacks
scripts/fetch_pc_rtc.py   fetch Sentinel-1 RTC clips and write a manifest, no account
scripts/score_run.py      scores downloaded scenes; prints only the public summary
scripts/fetch_series.py   dated per-site series for the step test (amendment 5)
scripts/score_series.py   step and shift scores; prints only the public summary
scripts/archive_gap.py    how much of a region Sentinel-1 imaged each year
docs/critique.md          running critique of this study, newest first
tests/                    tests for every module; made-up inputs only in tests/fixtures/
local/                    (git-ignored) footprints, downloads, per-site results
```

## Checking your own confirmed burnings against fire satellites

`scripts/fire_check.py` asks whether NOAA's VIIRS fire product flagged places that a
monitor has already confirmed as burned, against the same places shifted 5 km and the
same places a year later. It reads the open NOAA buckets on AWS and needs no login.

```
python scripts/fire_check.py scan --events my_events.csv --aois local/my_aois.geojson --out local/fire_mine
python scripts/fire_check.py summary --events my_events.csv --aois local/my_aois.geojson --out local/fire_mine
```

The events CSV uses this repo's event schema; only rows of kind `burned` are checked,
and each file is one group in the summary. Footprints and every output stay under a
`local/` folder, which git ignores; the script refuses any other output folder. The
defaults (1 km radius, 5 km shift, flags 7 to 9) are the ones fixed in
`docs/preregistration_fire.md`; change them only before you look at results. The summary
prints counts and one-sided Fisher p values per group, never positions. A flag is a
lead, not proof of arson: farm and bush fires look the same from orbit.

Ask first how your sites were found. If fire flags helped find or date them, the hit
rate is not independent of the product and reads high. Pass `--source-thermal` a CSV
(`event_id`, `thermal`: 1 if your own fire check found a detection at the site) and the
summary adds a pooled table of your check against this run, as in `docs/fire_flags.md`.

## Running the tests

```
cd sudan_radar
python -m pip install -e ".[test,raster,nisar]"
python -m pytest
```

## Status

Fire flags (17 December 2026): NOAA's VIIRS fire product flagged 56 to 57% of the 55
confirmed burned villages within 1 km, against about one in ten nearby or a year later;
the misses were not cloud. See `docs/fire_flags.md`.

- [x] Novelty check
- [x] Guardrails, event schema, change detection, scoring, with tests
- [x] Scene search for Sentinel-1 and NISAR per event window
- [x] Event table for the 41 communities in Yale HRL's razing report (ids only)
- [x] Footprints for those communities in `local/aois.geojson` (200 m discs from the report's appendix; never committed)
- [x] Controls: the same sites in 2021 and 2020 over the same dates (amendment 3)
- [ ] Coverage probe and run plan on a machine that can reach ASF
- [x] Raster loading (GeoTIFF for Sentinel-1 RTC and coherence, NISAR GCOV) and an end-to-end scoring script
- [x] First real scores (16 December 2026): Sentinel-1 backscatter does not detect the 2024 burnings; AUC 0.21 on the primary comparison, no site above threshold. See `docs/critique.md`.
- [x] Amendment 7 (18 December 2026): village size explains part of the reversed result (largest third AUC 0.36, smallest 0.12, all below 0.5) [likely]; the vegetation test waits on a blocked image host. See `docs/critique.md`.
- [x] A dry-season table (Yale's 14 Kutum communities, October 2024), pre-registered: could not run, because Sentinel-1 did not image those sites in 2022 or 2023 and once in 2024. See `docs/critique.md`.
- [x] Per-site coverage counter (`scripts/pc_site_coverage.py`)
- [x] Dry-months step test (amendment 5): fails; an exploratory VH darkening hint is pre-registered as amendment 6. See `docs/critique.md`.
- [x] The radar blind spot: Sentinel-1 took almost no images of central Sudan from 2022 to April 2025. See `docs/radar_blind_spot.md` and `scripts/archive_gap.py`.
- [ ] A dry-season test on events from 2025 or later, and coherence
- [ ] Events after June 2026 for a NISAR run

### First real run, on your own machine

Planetary Computer, which serves Sentinel-1 backscatter, is reachable from the cloud
machine this was built on. ASF, which NISAR and Sentinel-1 coherence need, is not, so
those runs happen on your own machine. Nothing in these steps puts a location in the repository;
run `python sudan_radar/scripts/check_public_safe.py` before every commit anyway.

**The shortest path needs no account at all.** For the Sentinel-1 half of the study
(the 2024 Yale events), do steps 1, 5 and 6 below, then fetch terrain-corrected
backscatter from Microsoft's Planetary Computer, which hands out read access without a
login, and score it:

```
python sudan_radar/scripts/fetch_pc_rtc.py \
    --events sudan_radar/data/events_yale_hrl_2024.csv sudan_radar/data/<controls>.csv \
    --aois sudan_radar/local/aois.geojson \
    --scenes sudan_radar/local/scenes_s1 \
    --manifest sudan_radar/local/manifest_s1.json
```

It sends the catalogue a box about a kilometre around each settlement, never the
footprint, reads only that box from each scene, and prints only how many events have
two scenes before and two after. Then run step 10 with that manifest. (The first
real run used this path on 16 December 2026 and it worked end to end. Add
`--relative-orbit 138` to match amendment 3.)

The full path, including NISAR, needs an Earthdata login:

1. **Set up and test.**
   ```
   git clone https://github.com/VaishGajaraj/humanitarian && cd humanitarian
   python -m venv .venv && source .venv/bin/activate
   python -m pip install -e "./sudan_radar[test,raster,nisar]"
   python -m pytest sudan_radar
   ```
2. **Get a NASA Earthdata Login** and store it in `~/.netrc` (never in the repo).
   Searching is open; downloading NISAR and ordering Sentinel-1 terrain-corrected
   products through ASF both need it.
3. **Write coarse region outlines** to `sudan_radar/local/regions.json`, as
   `{"North Darfur": "<WKT polygon>", ...}`. State-level boxes are enough; this step
   only counts scenes.
4. **Check coverage first.** This answers the biggest open question: does radar see
   these areas often enough?
   ```
   python sudan_radar/scripts/coverage_probe.py --regions sudan_radar/local/regions.json \
       --start 2023-04-01 --end 2026-12-31 --out sudan_radar/results/coverage.csv
   ```
   The output holds region names and monthly counts only, so it is safe to commit.
   Watch for months with zero Sentinel-1 scenes (the 2022 to 2025 gap) and for when
   NISAR scenes start.
5. **Build private footprints** in `sudan_radar/local/aois.geojson`: one polygon per
   community, with `properties.event_id` set to the matching `yhrl24-NN` id. The Yale
   report's appendix lists the communities in the same order as the event table.
6. **Pick control settlements**: nearby villages with no reported damage over the
   same dates. Give them ids such as `ctrl24-NN` in a new table under `data/` with
   `kind` set to `control` and no names, and add their footprints to `aois.geojson`.
7. **Plan the stacks.**
   ```
   python sudan_radar/scripts/plan_run.py \
       --events sudan_radar/data/events_yale_hrl_2024.csv sudan_radar/data/<controls>.csv \
       --aois sudan_radar/local/aois.geojson --out sudan_radar/local/results/plans.json
   ```
   It prints how many events have at least two scenes before and two after on one
   track, per sensor and season.
8. **Download the scenes it names** into `sudan_radar/local/` (git-ignored):
   Sentinel-1 terrain-corrected backscatter through ASF HyP3, and NISAR with
   `earthaccess` using the short names `NISAR_L2_GCOV_V1` (backscatter) and
   `NISAR_L2_GSLC_V1` (for coherence).
9. **Write a manifest** at `sudan_radar/local/manifest_<run>.json` listing, per event
   id, the scene files before and after its window (one track per event, from step 7's
   plans).
10. **Score the run.** Use the thresholds fixed in `docs/preregistration.md`.
   ```
   python sudan_radar/scripts/score_run.py \
       --events sudan_radar/data/events_yale_hrl_2024.csv sudan_radar/data/<controls>.csv \
       --aois sudan_radar/local/aois.geojson \
       --manifest sudan_radar/local/manifest_s1.json \
       --signal backscatter --reader geotiff --sensor "Sentinel-1 RTC (C-band)" \
       --threshold 3.0 --out sudan_radar/local/results/scores_s1.json
   ```
   Per-event scores stay in `local/`. What it prints (AUC, detection and false alarm
   rates by season, small groups withheld) is the only part meant to be shared.
   For NISAR backscatter use `--reader nisar_gcov`; for L-band coherence use
   `--signal coherence --reader nisar_gslc_pair`. Their internal dataset paths are
   unverified until a real Sudan granule is opened.

Notes:
- Made-up inputs (`tests/fixtures/`) only check that the code runs end to end. No
  result in this study comes from them; every reported score is from real Sentinel-1.
- **NISAR coherence resolution.** NISAR's ready-made interferogram product (GUNW)
  carries coherence at 20 m in its wrapped-interferogram layer and 80 m in its
  unwrapped layer (label: likely, from the product layout the Understory repo
  reads). At 20 m a village of a few hundred metres is still around a hundred
  pixels, so GUNW's 20 m coherence may be enough for village-level change, and it
  needs no interferogram processing of our own. Single huts stay far below either
  posting. For finer coherence, form it from NISAR GSLC (5 m to 10 m):
  `--reader nisar_gslc_pair` with manifest items that are pairs of granules, e.g.
  `"pre": [["a.h5", "b.h5"], ["b.h5", "c.h5"]]`. Coherence is estimated on GSLC's own
  pixels with a 5 by 5 window, then averaged onto the 10 m grid. This assumes the
  GSLCs of one track share a grid with topographic phase already removed (label:
  likely; to be confirmed on a real pair). The NISAR file reading and coherence come
  from `understory-core` in the Understory repo, which owns NISAR code; the `nisar`
  extra installs it.
- **NISAR over Sudan is not yet confirmed.** The mission's reference plan shows global
  ascending and descending passes, but I could not confirm acquisitions over Sudan
  from pages readable here. Step 4 answers it.
- The 2024 Yale events predate NISAR's public data (passes from 17 June 2026, released
  from 20 July 2026), so they can only
  test Sentinel-1. Most windows are the report's overall 31 March to 12 June 2024.
- Blocked on: a NASA Earthdata account for NISAR downloads. The cloud machine this was
  built on cannot reach ASF or Planetary Computer, so every real run happens locally.
