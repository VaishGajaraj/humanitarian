# Climate and extremism: is the measuring stick broken where armed groups rule?

Much of the evidence that drought feeds armed groups rests on satellite rainfall
records. Those records are partly anchored to rain gauges, and gauges need people to
read and report them. This project asks a measurement question first, before any causal
one: **after armed groups take hold of an area, do two independent open rainfall records
agree less about how wet each season was, and do the open gauge records thin out?**

It does not test whether climate causes extremism. The literature on that is contested
(see [research/literature.md](research/literature.md)), and the event data a causal test
would need cannot be reached from this setup.

## Design (pre-registered)

The tests were written and committed in [PREREGISTRATION.md](PREREGISTRATION.md) before
any rainfall or gauge value was read.

- Five pairs of areas, each a group of first-level regions: an area where an armed group
  took hold in a given year, and a nearby area with a similar rainy season where none
  did (Lake Chad 2009, central and northern Mali 2012, the Liptako border 2015, southern
  Somalia 2007, the Euphrates and Tigris valleys 2014).
- **D**: how far apart the two records' standardised season totals are, averaged over
  the area's 0.25 degree cells. **F**: the share of cells one record calls a dry season
  and the other does not. **G**: days of rain-gauge data in the open GHCN-Daily archive.
- Each measure's treated-minus-control gap, after the onset year against before
  (difference in differences), with a bootstrap interval.

## Results

See [results/tests.md](results/tests.md). Per-area, per-season numbers are in
[results/area_years.csv](results/area_years.csv), sources and sizes in
[results/provenance.json](results/provenance.json). No coordinates or cell values are
published.

## Data (all open, all fetched from the original publishers' open buckets)

- PERSIANN-CDR daily, NOAA climate data record (AWS bucket `noaa-cdr-precip-persiann-pds`).
- CMORPH-CDR daily 0.25 degree, NOAA climate data record (`noaa-cdr-precip-cmorph-pds`).
- GHCN-Daily station records, NOAA NCEI (`noaa-ghcn-pds`).
- Natural Earth admin-1 outlines (public domain).

## Running it

```
pip install -e ../common -e ".[test]"
climex rain            # about 17 GB of daily files, summed by month into local/ (git-ignored)
climex run             # gauges, measures, tests; writes results/
pytest
```

Shared pieces (time periods, grids, regions, S3 listing, gridded file reading, safety
checks, ledger writing, statistics) live in [../common](../common) and are used by
gapwatch too.
