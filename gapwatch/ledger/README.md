# Free radar coverage ledger, 2019 to Q3 2026

This ledger records, for each crisis country and each quarter (three-month period), how
much of the country Europe's free Sentinel-1 radar satellites photographed. Radar works
through cloud and at night, so where it stops, the only free all-weather record stops too.
A square of ground counts as "dark" in a quarter when it got fewer than 3 radar passes.

Built on 16 December 2026 with `gapwatch ledger` over the 36 countries on the watchlist
(the INFORM Severity Index, a public rating of humanitarian crises, June 2026, High or Very
High). One archive: Microsoft Planetary Computer's list of Sentinel-1 GRD scenes (GRD,
"Ground Range Detected", is the standard processed radar image). Country level only.

## What it shows

Seven dark spells (runs of quarters with at least 25% of a country's squares below 3
radar passes):

| Country | Spell | Worst share dark | Reading |
|---|---|---|---|
| Sudan | 2022 Q1 to 2025 Q1 | 91% | The known gap. Median cell got 0 passes for 13 quarters. 92% weighed by land (19 Dec 2026). |
| Chad | 2022 Q1 to 2025 Q1 | 82% | 46 to 47% dark every quarter from 2022 Q2 to 2025 Q1. |
| Libya | 2022 Q1 to 2025 Q1 | 72% | The south. Median cell got 0 passes. |
| South Sudan | 2022 Q1 to 2025 Q1 | 40% | About 30% dark throughout. |
| Colombia | 2022 Q1 to 2024 Q2 | 59% | About 30% dark, then 14% until 2025 Q1. The east. |
| Central African Republic | 2022 Q1 only | 68% | Then about 20% dark until 2025 Q1, under the threshold. |
| Eritrea | 2019 Q1 only | 33% | Early in the catalogue; likely a plan change, not checked. |

Every long spell starts in 2022 Q1, the first quarter after the Sentinel-1B satellite
failed on 23 December 2021. Each ends in 2025 Q1 or Q2, when data from the next satellite,
Sentinel-1C, became open. 2022 Q1 is darker than the quarters after it nearly everywhere.
The European Space Agency (ESA) appears to have rebalanced the remaining satellite
Sentinel-1A's plan in spring 2022 (likely; not checked against ESA's plans).

## Spot checks in a second archive (NASA's ASF, every product type, raw included)

NASA's Alaska Satellite Facility (ASF) keeps its own copy of the Sentinel-1 archive.

- Sabha, southern Libya: 0 products from 2022 to 2024. Confirmed.
- Puerto Carreño, eastern Colombia: 0 products in 2022 and 2023. Coverage returned on 15
  August 2024 (Sentinel-1A, path 25). Confirmed. Mitú and Inírida, also in the east, had 0
  Planetary Computer images in 2023. Bogotá, Cúcuta and Leticia kept coverage.
- Khartoum, Wad Madani, El Obeid (Sudan): 0 in 2023 to 2024; see `../../RETRO.md`.

## Both archives, every quarter (16 December 2026)

The quarterly job counted all 36 countries in both Planetary Computer and NASA's ASF
(Actions run 49734474119, about 1 hour 45 minutes). Of 1,116 country-quarters, one
disagrees by more than 10 points: Eritrea in 2023 Q4 (16% dark in Planetary Computer, 0%
in ASF). Both archives give the same seven spells, with the same dates. The worst shares
differ by at most 10 points (South Sudan 40% against 30%). [confirmed]

## How to read it

- `ledger.csv`: one row per country and finished quarter: grid squares (0.25 degrees,
  about 28 km), median separate passes per square, share of squares below the minimum,
  share with none, number of passes, satellites.
- `spells.csv`: the runs above.
- `provenance.json`: every catalogue search, without its search box.

## Limits

- The country shares are confirmed in a second archive for these 36 countries (above).
  For the rest of the world (`world/`) they come from one archive.
- The list is 36 crisis countries, so the edges of a gap stop at the list. The rest of the
  world is now in `world/`. The gap ran across about 20 countries and nearly a quarter of
  the world's land outside Antarctica, and eastern Colombia's piece continues into
  Venezuela, Guyana, Bolivia and Paraguay.
- A country share hides where inside the country the gap was. City spot checks are the
  only finer view here.
