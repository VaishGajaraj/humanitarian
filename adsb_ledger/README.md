# Where open flight tracking cannot hear aircraft

Maps of GPS jamming are built from what open flight-tracking networks hear: aircraft
broadcast their own GPS position and a number (NIC) saying how much to trust it, and
volunteer receivers on the ground pick it up. Where the number drops, the map turns red.
Where nobody is listening, the map shows nothing, and nothing looks the same as no
jamming. This ledger counts, per country per quarter, how much of the land that aircraft
actually fly over is heard well enough to be judged at all. It is the denominator under
the jamming maps.

Status: pre-registered 16 December 2026 (commit ea1f4b0) before any sample day was
counted; all 35 days counted the same evening. Findings K to M are in
[`results/FINDINGS.md`](results/FINDINGS.md): H1 supported, H2 not supported.

## Data

- Positions: the daily public archive of [adsb.lol](https://adsb.lol), published under
  the Open Database License at github.com/adsblol/globe_history_2024, _2025 and _2026.
  It holds everything adsb.lol's ground receivers and partners heard. It has no
  satellite positions.
- Country outlines: Natural Earth 1:50m, downloaded each run, never stored here.
- Crisis countries: `../gapwatch/data/watchlist.csv` (INFORM Severity Index, High or
  Very High, June 2026).

## Sample

The 15th of every month, January 2024 to November 2026 (35 days). Where adsb.lol kept
two copies of a day (prod and staging), the larger is used. The release used for each
day is recorded beside its counts.

## Counting (scripts/day_cells.py)

Per 1-degree square per day, counts only, never an aircraft id:

- heard: distinct (aircraft, 15-minute slot) pairs with a position in the square.
- unheard: pairs inferred flown through the square but not heard there. An aircraft's
  trace has a gap of more than 5 minutes and at most 4 hours, both ends at 10,000 ft or
  higher, implied speed 150 to 600 knots; the great circle across the gap is walked in
  steps of 20 km or less.
- NIC: direct ADS-B positions with a NIC value, and how many of them had NIC below 7.

The unheard count only sees aircraft that were heard on both sides of a gap. A flight
that is never heard (a domestic flight inside a country with no receivers) leaves no
trace at all, so both "flown" and "unheard" are floors.

## Ledger (scripts/aggregate.py)

Per square per quarter, summing that quarter's sample days:

- flown: any heard or unheard slot.
- measurable: heard slots at least 8 per sample day, and at least half of the flown
  slots heard.

Per country per quarter, by land area (a square split between countries is shared by
area): flown km2, measurable km2, heard and unheard slots, and the low-NIC share in its
measurable squares.

## Pre-registered tests

- H1. In the INFORM High and Very High countries, the median country-quarter has less
  than half of its flown land measurable. Supported if the median share is below 0.50.
- H2. In the Copernicus countries (EU 27, Norway, Iceland), every country-quarter has at
  least 0.90 of its flown land measurable.

Anything else in `results/` is descriptive, and `results/jamming_check.md` is exploratory.

## What this will not do

No aircraft tracks, ids, callsigns or receiver locations are written anywhere: only
counts per 1-degree square and per country. It does not locate jammers or any other
emitter. Low-NIC shares are reported only for squares that are measurable, and a low
NIC can also come from old equipment or a faulty unit, so it is a hint, not a finding.

## Run

    python scripts/country_squares.py cache/squares.csv
    scripts/run_sample.sh          # about 2.5 minutes a day on 4 cores
    python scripts/aggregate.py
    python scripts/jamming_check.py   # exploratory
