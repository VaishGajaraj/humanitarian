# People in the dark, 2021 to 2023

Built on 16 December 2026 with `gapwatch exposure`, run on Natural Earth's public list
of 7,342 populated places, each weighted by its population and counted once a quarter.
A city counts as dark in a quarter when the 0.25 degree square around its centre got
fewer than three Sentinel-1 passes. One archive (Microsoft Planetary Computer); the
NASA (ASF) archive is the next check. Country and year totals only: no city's position
is published.

## What it shows

**In 2022 and 2023, about 7% of the world's listed city-dwellers lived where free
radar went dark: about 150 to 170 million people in an average quarter, against under
1% (5 million) in 2021.** [confirmed for this archive]

| Year | Share of city population dark | People dark, average quarter | Countries with any |
|---|---|---|---|
| 2021 | 0.2% | 5 million | 11 |
| 2022 | 7.3% | 167 million | 40 |
| 2023 | 6.5% | 147 million | 39 |

That is far less than the share of land that went dark (nearly a quarter, `../world/`),
because the hole lay mostly over desert, steppe and Siberia. But where it covered
cities, it covered whole ones. In 2023, by share of each country's listed city
population:

- **Zimbabwe:** 98% dark.
- **Angola:** 97%.
- **Mongolia:** 96%.
- **Sudan:** 89%, about 10 million people.
- **North Korea:** 67%.
- **Kazakhstan:** 50%.
- **Zambia:** 49%.
- **Russia:** 42%, about 34 million people, the largest number anywhere.
- **Brazil:** 25%, about 31 million people.

Single cities checked directly (the square around the centre, Sentinel-1 passes in
each quarter of 2023): Rio de Janeiro 0, 0, 0, 0; Pyongyang 0, 0, 0, 0; Luanda 0, 0,
0, 0; Harare 0, 0, 0, 0; Novosibirsk 0, 0, 0, 0. For contrast, São Paulo 21, 22, 18,
15; Los Angeles 22, 24, 17, 20; Shanghai 8, 7, 7, 8. [confirmed for this archive]
Rio's area had 13 to 16 passes a quarter in 2021 and none in the second half of 2022;
coverage was back in 2024.

The big disasters of those years were not in the hole: the quarters of the
Turkey and Syria earthquakes (2023 Q1), Pakistan's floods (2022 Q3), Morocco's
earthquake (2023 Q3) and Afghanistan's (2023 Q4) were all about 0% dark at country
level, and Derna, hit by Libya's floods in September 2023, had about 30 scenes a
quarter that year while most of Libya's south was dark. [confirmed for this archive]
So the gap mostly missed the places that made the news. Whether that was luck or
emergency ordering (the Copernicus emergency service can ask for extra acquisitions
over a disaster) is not something the archive says. [unverified]

## How it was made

1. `python scripts/city_quarters.py local/cities/ne_places.geojson local/cities/part0.csv 2021,2022,2023 0 6`
   (run for parts 0 to 5) writes one row per city per quarter into the git-ignored
   `local/` folder.
2. `gapwatch exposure --events local/cities/part0.csv --from-year 2021 --to-year 2023 --local local --out local/cities/out0`
   for each part.
3. The six parts' country-year rows are summed into `countries.csv` and `global.csv`;
   "people per quarter" is the population summed over the four quarters, divided by four.

## What it does not show

- **Cities only.** Natural Earth lists cities and towns, about 2.4 billion people. The
  rural people of Darfur, Kordofan, Chad and the Sahel, where the radar hole was widest,
  are not counted, so the real number of people under the hole is higher. A gridded
  population layer would fix this; none was reachable from here.
- **Populations are Natural Earth's `pop_max`,** a metropolitan figure of uneven date.
  Neighbouring places in one metro area can overlap, so treat the totals as an order of
  magnitude, not a census.
- **One square per city.** A big metro area spans several squares; only the one around
  its listed centre is checked.
- **Outlines.** Places are matched to countries with Natural Earth's coarse 1:110m
  outlines. 5,628 of 88,008 city-quarters (about 4% of the listed population, mostly
  small coastal and island places) fall outside every outline and are left out.
- **Dark is not unseen.** Optical satellites kept seeing many of these cities in clear
  weather (`../blind/`). Dark means no free radar, which matters most under cloud, at
  night and for measuring ground movement.

Critique entries 26 to 28 in `../../docs/critique.md`.
