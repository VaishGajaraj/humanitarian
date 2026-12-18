# common: shared parts for every project in this repository (`hcommon`)

Small, tested modules that more than one research question needs. Each takes its
network access as an argument, so tests run offline and callers choose how to fetch.

```
pip install -e ./common            # standard library only
pip install -e "./common[geo]"     # shapely, for outlines and grid cells
pip install -e "./common[gridded]" # numpy and h5py, for gridded climate files
pip install -e "./common[vision]"  # torch, transformers, pillow, for text in photos
```

| Module | What it does |
|---|---|
| `hcommon.periods` | Quarters, quarter keys ("2022 Q1"), and seasons that cross New Year, named by their last month's year. |
| `hcommon.grid` | Global regular grid: the cell holding a point, cell bounds and true area, cells centred in an outline. |
| `hcommon.regions` | Natural Earth country and first-level region outlines, cached; union of named regions into a study area. |
| `hcommon.http` | Download with retries (no retry on a refusal) and a cache written atomically. |
| `hcommon.s3` | List any public S3 bucket (AWS open data) by prefix, following continuation pages. |
| `hcommon.gridded` | Read a box of a global 0.25 degree netCDF4 file into an array on the shared grid, whichever way the file stores rows; average a finer monthly grid (CHIRPS) into the same cells. |
| `hcommon.imagetext` | Read the text lines in a photo (signs, street plates) with Florence-2 base, MIT licence; model libraries load only when a reader is made (`[vision]` extra). |
| `hcommon.ucdp` | Download UCDP's Georeferenced Event Dataset once and read typed rows (date, point, location precision, source count, deaths). |
| `hcommon.events` | Read any CSV of dated, located items (date, latitude, longitude, weight) and place them in areas. |
| `hcommon.ledger_io` | Write tables and provenance (sources, settings, code version) atomically, refusing shapes and coordinates. |
| `hcommon.safety` | Refuse records that carry a shape or coordinate, and text that holds a coordinate pair. |
| `hcommon.compare` | Join two country-by-quarter ledgers and mark where both were dark (free radar and flight tracking, coverage and events). |
| `hcommon.stats` | Treated-minus-control gaps, difference in differences, a year-resampling bootstrap, rank correlation, within-group slopes with a permutation test, two-way fixed-effect slopes with a unit bootstrap, and a within-unit permutation test of treated days against a unit's own control days. |

Used by [`gapwatch/`](../gapwatch/), [`climate_extremism/`](../climate_extremism/) and [`adsb_ledger/`](../adsb_ledger/).

A note for anyone adding a project: do not list `hcommon` as a dependency in a
`pyproject.toml`. It is not on PyPI, and naming it there would let pip look for a
package of that name on the public index. Install it from this folder instead.
