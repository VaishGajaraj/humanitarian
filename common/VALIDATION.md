# Validation log: common

This log records checks of the shared code (`hcommon`) that every project here uses.

## 23 December 2026: fresh re-review

Every module was read line by line. The statistics were compared with scipy, or with a
plain regression written out in full, on random numbers.

| Part | What was redone | Verdict |
|---|---|---|
| Rank correlation, median, trend removal, slopes with group, two-way and per-unit-trend effects | Compared with scipy, numpy and full regressions | same to at least 14 decimals |
| Permutation tests | 300 runs each with no real effect | p below 0.05 in 4 to 8% of runs, as expected |
| `bootstrap_mean_did` | 400 to 600 runs with a known answer | "95%" ranges held the truth 92.5% of the time when pairs are unrelated, 87% when three of five share a comparison area. `shared_years=True` added: 93% |
| `two_way_bootstrap`, `panel_bootstrap` with periods and blocks | 150 to 200 runs with a known answer | cautious: held the truth 99.5 to 100% of the time. Now said in the docs |
| `block_bootstrap_corr` | 300 runs each | held the truth 90 to 94% of the time: slightly narrow |
| `gridded.read_daily` | 25 random days of each NOAA record, eight areas, against a separate reader | same (largest gap 0.000003 mm) |
| `ucdp`, `gdelt`, area placement, seasons | Recounts from fresh downloads (see [climate_extremism](../climate_extremism/VALIDATION.md)) | same counts |

Faults fixed, each with a test that fails without the fix (`tests/test_review_dec23.py`,
`tests/test_gdelt.py`):

- `s2ndvi.search` read only the first 200 scenes. A two-year window at one place has 277.
- `gdelt.fetch_day` reused a folder filtered for other codes or another box.
- `regions.load_countries` listed a country twice when its two codes differ (South Sudan).
- `buildings.area_near_from_v3` missed buildings across the border of a data file.
- `safety` let coordinates through inside a tuple, or written longitude first with three
  digits before the point.

No published figure used the faulty paths, as far as the code shows: the greenness check
uses windows of at most 180 days, no project calls the country, building or tuple paths, and the
climate study has only ever asked GDELT for one choice of codes and box.
