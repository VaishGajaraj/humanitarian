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
                          41 burned communities from Yale HRL's Mar 2026 report, by id only
src/sudan_radar/
  guardrails.py           location scanner, claim labels, safe wording
  events.py               ground-truth event schema; private footprint loader
  change.py               backscatter t-test, coherence drop, footprint scores
  validate.py             AUC and rates, split by season; public summary
  search.py               ASF SearchAPI client (stdlib only), per-track stack planning
scripts/check_public_safe.py
scripts/coverage_probe.py scenes per region and month, from private outlines
scripts/plan_run.py       which events have usable before/after stacks
scripts/demo_synthetic.py end-to-end plumbing check on simulated scenes
tests/                    synthetic-data tests for every module
local/                    (git-ignored) footprints, downloads, per-site results
```

## Running the tests

```
cd sudan_radar
python -m pip install -e ".[test]"
python -m pytest
```

## Status

- [x] Novelty check
- [x] Guardrails, event schema, change detection, scoring, with tests
- [x] Scene search for Sentinel-1 and NISAR per event window
- [x] Event table for the 41 communities in Yale HRL's razing report (ids only)
- [ ] Footprints for those communities in `local/aois.geojson` (from the report's appendix; never committed)
- [ ] Control settlements: nearby villages with no reported damage over the same dates
- [ ] Coverage probe and run plan on a machine that can reach ASF
- [ ] Raster loading (Sentinel-1 RTC via ASF HyP3, NISAR GCOV) and first scores
- [ ] Events after June 2026 for a NISAR run

### Next run, on your own machine

```
python sudan_radar/scripts/coverage_probe.py --regions sudan_radar/local/regions.json \
    --start 2023-04-01 --end 2026-12-31 --out sudan_radar/results/coverage.csv
python sudan_radar/scripts/plan_run.py --events sudan_radar/data/events_yale_hrl_2024.csv \
    --aois sudan_radar/local/aois.geojson --out sudan_radar/local/results/plans.json
```

Notes:
- `demo_synthetic.py` separates burned and control sites perfectly because the simulated
  damage is clear. That only shows the code path works; it says nothing about Sudan.
- NISAR's GUNW coherence layer is 80 m per pixel, too coarse for most villages. GCOV
  backscatter comes at 10 m to 20 m. For L-band coherence at village scale, plan to form
  interferograms from NISAR GSLC instead (per ASF's NISAR products overview).
- The 2024 Yale events predate NISAR's public data (from 17 June 2026), so they can only
  test Sentinel-1. Most windows are the report's overall 31 March to 12 June 2024.
- Blocked on: a NASA Earthdata account for NISAR downloads. The cloud machine this was
  built on cannot reach ASF, so searches run locally.
