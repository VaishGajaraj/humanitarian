# Climate and extremism: is the measuring stick broken where armed groups rule?

Much of the evidence that drought feeds armed groups rests on satellite rainfall
records. Those records are partly anchored to rain gauges, and gauges need people to
read and report them. This project asks a measurement question first, before any causal
one: **after armed groups take hold of an area, do two independent open rainfall records
agree less about how wet each season was, and do the open gauge records thin out?**

A second, separately pre-registered part ([PREREGISTRATION_events.md](PREREGISTRATION_events.md))
adds UCDP's conflict-event data and a third rainfall record (CHIRPS) and asks two more
questions: are events recorded less well in dry seasons, and does the choice of rainfall
record change what a climate-conflict study finds?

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

## Results, part 2

See [results/events/tests.md](results/events/tests.md). UCDP's events were not located or
sourced any worse in dry seasons. The pre-registered test of rainfall records passed (the
answer changed with the record in all five areas), but a validation pass on Dec 17 found
that result rests partly on intervals that were too narrow. With season-years resampled
too (an unplanned check), only the Euphrates and Tigris area shows a clear link, and
there the record decides it: PERSIANN and CHIRPS find more fighting in drier seasons,
CMORPH finds none. That link survived three tougher checks fixed in advance (Amendment
1: whole one-degree blocks of cells resampled, previous season's rain, event counts), but
failed a placebo fixed in advance (Amendment 2): next season's rain shows the same link,
so it is not an effect of rain on fighting. One decisive retest fixed in advance
(Amendment 3: this, last and next season's rain together, plus a separate trend for
every cell) then found no link in any record, so the link is **retired**: it came from
slow cell-by-cell rainfall trends lining up with where fighting was recorded. The study
now reports no rain-fighting link that survives in any of the five areas. What still
stands is that the choice of rainfall record changes what a simple study finds.

## Results, part 3

See [results/gdelt/tests.md](results/gdelt/tests.md), pre-registered in
[PREREGISTRATION_gdelt.md](PREREGISTRATION_gdelt.md) before any GDELT event was read.
GDELT, an automated record coded from news reports, follows UCDP month to month in three
of the five areas (Lake Chad, Liptako, Euphrates and Tigris) and not at all in southern
Somalia, so the tracking test failed (4 of 5 needed). GDELT piles events onto one place far
more than UCDP in Mali. With the decisive model from Amendment 3, GDELT shows no rain link
in any area either: 0 of 45 intervals exclude zero, about 2 expected by chance. The two
records agree there is no season-to-season rain-fighting link here.

`python scripts/validate.py` refetches a sample of every input from the original
publishers and checks the committed results against it (see RETRO.md, Dec 17).

## Data (all open, all fetched from the original publishers' open buckets)

- PERSIANN-CDR daily, NOAA climate data record (AWS bucket `noaa-cdr-precip-persiann-pds`).
- CMORPH-CDR daily 0.25 degree, NOAA climate data record (`noaa-cdr-precip-cmorph-pds`).
- GHCN-Daily station records, NOAA NCEI (`noaa-ghcn-pds`).
- Natural Earth admin-1 outlines (public domain).
- UCDP Georeferenced Event Dataset 26.1 (ucdp.uu.se, CC BY 4.0, as stated on UCDP's
  download page).
- CHIRPS v3.0 monthly (Climate Hazards Center, UC Santa Barbara).
- GDELT 1.0 Event Database, daily exports (the GDELT Project, https://www.gdeltproject.org/;
  "available for unlimited and unrestricted use", citing the GDELT Project with a link).

## Running it

```
pip install -e ../common -e ".[test]"
climex rain            # about 17 GB of daily files, summed by month into local/ (git-ignored)
climex run             # gauges, measures, tests; writes results/
climex events          # part 2: UCDP events and CHIRPS; writes results/events/
python scripts/fetch_gdelt.py   # part 3: GDELT daily files, filtered, into local/gdelt/
climex gdelt           # part 3: GDELT against UCDP; writes results/gdelt/
pytest
```

Shared pieces (time periods, grids, regions, S3 listing, gridded file reading, safety
checks, ledger writing, statistics) live in [../common](../common) and are used by
gapwatch too.
