# The rest of the world, 2019 to 2026

Built on 16 December 2026 with `gapwatch ledger` over every Natural Earth country not
on the crisis watchlist: 137 countries, run in six parallel batches. With the 36 crisis
countries in `../`, that is 173 countries and about 109 million km² of land. Russia,
the United States, Fiji and Antarctica are left out: their outlines cross the date
line or are too wide for one search box. One archive (Microsoft Planetary Computer),
country level only.

## What it shows

**From 2022 to early 2025, about a fifth of the land counted here got fewer than three
free radar passes a quarter.** Before Sentinel-1B failed, it was under 2%. [confirmed
for this archive]

| Quarter | Share of land dark | Countries at least 25% dark |
|---|---|---|
| 2021 Q4 | 0.3% | 0 |
| 2022 Q1 | 21.9% | 25 |
| 2023 Q4 | 19.1% | 23 |
| 2025 Q1 | 17.0% | 19 |
| 2025 Q2 | 2.5% | 2 |
| 2025 Q3 | 0.6% | 0 |

Every quarter is in `global.csv`. "Share of land dark" weights each country's dark
share by its area (approximate, from the outline), so Australia and Kazakhstan count
for more than Guyana.

The gap was a set of regions, not a country:

- **Southern Africa's interior:** Angola, Namibia, Botswana, Zimbabwe, Zambia.
- **The eastern Sahara and the Nile:** Sudan, Chad, Libya, Egypt, Algeria, South Sudan.
- **Central South America:** Paraguay, Bolivia, Venezuela, Guyana, eastern Colombia,
  northern Argentina (to 2023).
- **Central and north-east Asia:** Kazakhstan, Mongolia, North Korea.
- **Australia's interior,** and a few small islands (the Falklands, the Solomon
  Islands, New Caledonia in 2022).

Spells for the 137 countries are in `spells.csv` and `LEDGER.md`; the crisis countries'
are in `../spells.csv`.

## Capitals that went dark, checked in two archives

Planetary Computer counts standard (GRD) images; NASA's ASF counts every product type,
raw included, so its numbers run several times higher for the same passes.

| City | GRD images, 2021 | 2022 to 2024 (Planetary Computer) | 2022 to 2024 (ASF, all products) |
|---|---|---|---|
| Luanda, Angola | 27, all Sentinel-1B | 0 | 0 |
| Astana, Kazakhstan | 22, all Sentinel-1B | 0 | 0 |
| Ulaanbaatar, Mongolia | 45, all Sentinel-1B | 2 (both 2024) | 16 |
| Windhoek, Namibia | 54, all Sentinel-1B | 66 | 222 in 2023 alone |

Luanda, a city of millions, had no free radar data at all for three years. Windhoek is
the counter-example: it was Sentinel-1B only in 2021, and Sentinel-1A picked it up.
Being covered only by the dead satellite made a place likely to go dark, not certain.
[confirmed, 16 December 2026; city-level points only]

## Why it matters for the Sudan work

Sudan's blind spot (`../../../sudan_radar/docs/radar_blind_spot.md`) was one piece of
this. Sudan was among the darkest large countries (83% of it in 2023, close to Angola's
86%), and it was the one with the largest war. What is still true: the Sahel's other
conflicts (Mali, Burkina Faso, Niger) kept coverage, and nobody added Sudan back once
the war started. What was wrong: earlier notes called the gap Sudan-specific. It was not.

## Limits

- One archive for the country shares; the city table is the only second-archive check
  here. The 36-country two-archive run is in the quarterly Actions job.
- Natural Earth 1:110m outlines are coarse. Small islands get few cells, so a 100%
  share for the Falklands is a handful of cells.
- Grid cells are 0.25 degrees, so a cell near the poles covers less ground than one at
  the equator. Within a country this matters little; the global share above uses
  country areas for that reason.
- 2022 Q1 is darker than the quarters after it nearly everywhere, the same transition
  seen in the crisis ledger (`../README.md`).
- Russia and the United States are missing, so the real total is larger, not smaller,
  if either lost coverage. Not checked.

## Files

- `ledger.csv`: one row per country and finished quarter, the same columns as `../ledger.csv`.
- `spells.csv`, `LEDGER.md`: dark spells for these 137 countries.
- `global.csv`: the 173 countries together, one row per quarter.
- `provenance.json`: every catalogue search, without its search box.
