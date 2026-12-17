# gapwatch: where free satellites stopped looking

`gapwatch` checks every country on a crisis watchlist and asks one question: in the
last 90 days, how much of it did free satellites actually see, compared with the same
weeks in earlier years? It flags areas that went dark, ranks them by how severe the
crisis is, and says what can still be used instead.

It exists because of a finding in this repository: Europe's free Sentinel-1 radar took
no images of central Sudan from early 2022 until April 2025, through the first two
years of the war (`sudan_radar/docs/radar_blind_spot.md`, re-checked in `RETRO.md`).
Nobody was counting. This tool counts.

## What it measures

- **Areas.** The watchlist (`data/watchlist.csv`): every country rated High or Very
  High in the INFORM Severity Index, June 2026 release (36 countries). The index score
  is the "stake". Country level only.
- **Sources.** Sentinel-1 radar (all-weather) and Sentinel-2 optical (scenes under 30%
  cloud), from Microsoft's Planetary Computer catalogue, which needs no account.
  Landsat can be added with `--sources sentinel-1,sentinel-2,landsat`.
- **Looks.** Each country is laid on a 0.25 degree grid (about 28 km). A cell gets one
  look for each distinct radar pass, or each distinct day with a clear optical scene,
  whose footprint covers the cell's centre. Using the centre stops a swath that grazes
  a cell's edge from counting.
- **Minimum.** One look a month: 3 in a 90-day window.
- **Flags.**
  - `RADAR_DARK` / `OPTICAL_DARK`: at least 25% of the country had fewer looks than
    the minimum.
  - `RADAR_DROP` / `OPTICAL_DROP`: the median looks per cell fell to half or less of
    the median in the same weeks of earlier years.
  - `NO_FREE_VIEW`: at least 25% of the country fell below the minimum on radar and
    optical at once.
- **Priority.** Stake times the share of the country with no usable free view, plus a
  quarter weight for radar-only gaps (optical still sees there, but not through cloud,
  smoke or at night).
- **What may still be used.** For each flag, a short list: NISAR, Copernicus EMS and
  UNOSAT through authorised users, the International Charter (natural disasters only),
  commercial open-data programmes, and coarse daily fire and night-light data. These
  are pointers to check, not promises.

## Run it

```bash
python -m pip install -e "./gapwatch[test]"
gapwatch run --watchlist gapwatch/data/watchlist.csv \
    --local gapwatch/local --out gapwatch/local/reports
```

Options: `--areas SDN,TCD` to run a few countries, `--end 2023-06-30` to look back,
`--days 90`, `--baseline-years 2`, `--also-year 2021` to add a fixed comparison year.
The report lands as `gapwatch_<end>.json` and `.md`, and each run lists flags that
appeared or cleared since the previous report in the same folder.

A full run of 36 countries makes a few hundred catalogue queries and takes on the
order of two hours. The scheduled workflow (`.github/workflows/gapwatch.yml`) runs it
monthly and keeps the report as a downloadable artifact.

### The ledger: every past quarter

```bash
gapwatch ledger --watchlist gapwatch/data/watchlist.csv --from-year 2019 \
    --local gapwatch/local --out gapwatch/local/ledger
```

`run` only flags the latest window, so a gap that has already closed never raises
a flag. `ledger` walks back through every finished quarter, radar only, and writes
`ledger.csv` (one row per country and quarter: cells, median passes per cell, share
of cells below 3 passes, number of passes, which satellites), `spells.csv` (runs of
consecutive quarters in which at least 25% of a country's cells were dark) and
`LEDGER.md`. Each country is searched once per year and split into quarters locally,
about two minutes per country for 2019 to now. A quarter that has not ended is left
out, because a part-quarter would read as a gap. Each country is saved in `<out>/areas/` as soon as it is
counted, so a stopped run started again skips the countries already done.

`--archive asf` counts NASA's Alaska Satellite Facility catalogue instead of
Planetary Computer (same satellites, catalogued separately; GRD_HD, IW mode). Then
`gapwatch compare a/ledger.csv b/ledger.csv` lists the quarters where the two
archives disagree by more than 10 points, or where one calls a quarter dark and the
other does not. The quarterly workflow job runs both archives and the comparison;
ASF is not reachable from every machine, so it runs there.

The published ledger is in [`ledger/`](ledger/). It holds country codes, counts,
shares and satellite names only.

`--source sentinel-2` (or `landsat`) counts days with a mostly cloud-free optical
scene instead of radar passes. Big countries can return more scenes than one search
allows; long searches are split in halves until they fit.

`--shard 2/6` runs every sixth country starting with the second, so a long list can
be split across parallel jobs. The workflow's `world` job does this for
[`data/world_watchlist.csv`](data/world_watchlist.csv) (the 140 countries off the
crisis list) in both archives, then joins the parts and lists the quarters where the
archives disagree.

### Blind spots: where nothing free saw

```bash
gapwatch blind --watchlist gapwatch/data/watchlist.csv --from-year 2022 --to-year 2024 \
    --local gapwatch/local --out gapwatch/local/blind
```

A radar gap matters less where cloud-free optical still looks, as it did over Sudan's
deserts. `blind` counts, per country and quarter, the share of cells radar missed,
the share optical missed and the share both missed: places with no free look of
either kind. It writes `blind.csv` and `BLIND.md`. Scene cloud cover is a
whole-scene figure, so the optical side is approximate in both directions.

### Events in the dark

```bash
gapwatch exposure --events gapwatch/local/events.csv --from-year 2022 --to-year 2024 \
    --local gapwatch/local --out gapwatch/local/exposure
```

Given a local CSV of dated, located events (for example UCDP's Georeferenced Event
Dataset: `date_start`, `latitude`, `longitude`, `best`, `where_prec`), `exposure`
counts per country and year how many events, and how many deaths, fell in a cell that
got fewer radar looks than the ledger's minimum in the event's own quarter. Events
with a vague location are counted and left out. The events file must sit in `local/`;
only `exposure.csv`, `totals.csv`, `meta.json` and `EXPOSURE.md` are written, with no
event or place in them. A plain `weight` column is read too: `scripts/city_quarters.py`
turns Natural Earth's populated places into city-quarters weighted by population, which
is how `ledger/people/` counts city-dwellers in the dark.


## Reusable parts

Each module works on its own and takes its network access as an argument, so other
projects in this repository can import it (`pip install -e ./gapwatch`) instead of
copying it.

| Module | What it does |
|---|---|
| `gapwatch.catalogue` | Search Sentinel-1 scenes in Microsoft Planetary Computer or NASA ASF for any outline and dates, with retries. |
| `gapwatch.boundaries` | Natural Earth country outlines, cached in a local folder. |
| `gapwatch.coverage` | Count passes over grid cells or points from scene outlines, with a swath-edge margin. |
| `gapwatch.ledger` | Build a country-by-quarter coverage table; quarter helpers. |
| `gapwatch.exposure` | Count dated, located items (any CSV of date, latitude, longitude, weight) that fell where the sensor was dark, by country and year. Counts only. `--minimum 1` asks for places with no pass at all. |
| `gapwatch.weigh` | Read ledger tables and average any column over any quarters, by country or weighted by land area. |
| `gapwatch.plans` | Read ESA's published Sentinel-1 acquisition plans (KML), combine overlapping files, and count planned passes per country on the ledger's grid; `gapwatch plan --check` sets them beside the archive. See `ledger/plans/`. |
| `gapwatch.chart` | One-page SVG of a share by quarter. |

Parts that are not about radar coverage (quarters and seasons, grid cells, outlines,
downloading, S3 listing, reading gridded files, event CSVs, ledger writing, safety checks
and statistics) now live in the shared package [`common/`](../common/) (`hcommon`), which
gapwatch and [`climate_extremism/`](../climate_extremism/) both import.

## Safety

- Country level only. The report holds country codes, counts, shares, flags and
  provenance, and refuses to write anything named like a shape or coordinate.
- Country outlines (Natural Earth, public) are cached in the git-ignored `local/`
  folder and never committed.
- Satellite acquisition plans are public, and these counts say only where free
  satellites did not look, not what happened there. They locate no person, village,
  camp or facility.

## Provenance

Every row of the report records, for each source and window, the catalogue, the
query (minus the bounding box) and how many items came back. The stake records its
source. Counts are **confirmed** for the catalogue named; why a gap exists is not
part of the report.

## Limits (honest)

- One catalogue. If Planetary Computer is missing scenes that ESA holds, the tool
  will call a covered area dark. The retrospective found small differences between
  Planetary Computer and NASA's ASF copy (for example 222 against 243 radar products
  for Kyiv in 2023 to 2024). Adding ASF as a second radar source is the next step.
- Country-wide shares hide smaller gaps. A dark strip covering 15% of a large country
  raises no flag. Lower `--cell` and the thresholds for a closer look.
- Cloud is judged per Sentinel-2 tile (about 110 km), not per cell, so a tile at 29%
  cloud counts as a clear look at every cell it covers, including the cloudy ones.
  Optical coverage is overstated, most in the rainy season.
- A look is not a usable image. Radar geometry, optical haze under the cloud limit,
  and snow are not checked.
- The INFORM score measures the severity of a humanitarian crisis, not how much
  satellites matter for it. It is a reasonable default, not a law.
- Coverage is not evidence. The tool shows where we are blind, never what happened.

## Design notes

The shape of the report borrows from corporate-intelligence products such as
WireScreen (`research/2026-12-16-wirescreen-teardown.md`): one profile per area,
flags with written reasons instead of opaque scores, provenance on every number, a
watchlist, and changes since the last run.

Choices made without asking, and why:

| Choice | Default | Why |
|---|---|---|
| Watchlist | INFORM Severity June 2026, High and Very High | Public, maintained by the EU JRC, covers conflict and disaster |
| Window | 90 days | About seven 12-day Sentinel-1 repeat cycles, so one missed pass does not flag a country |
| Minimum | 1 look per 30 days | Below that, "before and after" stops working for most uses |
| Dark threshold | 25% of the country | Sudan was 67% dark in 2023; Chad, at 39%, should also flag |
| Optical | Sentinel-2 under 30% cloud | Usable for most mapping; stricter limits would flag the tropics all the time |
| Baselines | same weeks, 1 and 2 years earlier | Seasonal cloud and acquisition plans repeat by season |
