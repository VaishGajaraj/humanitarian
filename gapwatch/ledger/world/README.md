# The rest of the world, 2019 to 2026

Built on 16 December 2026 with `gapwatch ledger` over every Natural Earth country not
on the crisis watchlist: 140 countries, including Russia, the United States and Fiji,
whose outlines are split into search pieces because they cross the date line. With the
36 crisis countries in `../`, that is 176 countries and about 135 million km² of land:
everything except Antarctica. One archive (Microsoft Planetary Computer), country level
only.

## What it shows

![Share of the world's land without free radar, by quarter, 2019 to 2026: under 3% before 2022, about a quarter from 2022 Q1 to 2025 Q1, then back under 3%](chart.svg)

Redraw it with `gapwatch chart gapwatch/ledger/world/global.csv --out gapwatch/ledger/world/chart.svg`.

**From 2022 to early 2025, nearly a quarter of the world's land outside Antarctica (21% to
25%, depending on the quarter) got fewer than three free radar passes a quarter.** In 2019 to
2021 it was between 0.7% and 2.9%.
[confirmed for this archive] Counting only the land-imaging mode used to map damage, it
was more than a quarter: about 28% of the land of 139 countries, the same in both
archives (below). [confirmed in two archives]

**Most of that land got no image at all, not just a few.** [confirmed for this archive]
Over 2022 Q1 to 2025 Q1, 21.9% of the land had no pass in a quarter, against 23.5% with
fewer than three; in 2019 to 2021, 0.7% had none. So the headline does not depend on the
three-pass line (`docs/critique.md` item 44).

| Quarter | Share of land dark | Area dark | Countries at least 25% dark |
|---|---|---|---|
| 2021 Q4 | 0.7% | 0.9 million km² | 0 |
| 2022 Q1 | 25.5% | 34.4 million km² | 26 |
| 2023 Q4 | 23.5% | 31.7 million km² | 24 |
| 2025 Q1 | 21.2% | 28.6 million km² | 20 |
| 2025 Q2 | 3.2% | 4.4 million km² | 2 |
| 2025 Q3 | 0.7% | 0.9 million km² | 0 |

**Weighed by land, not by grid square, the share is about a point higher: 22% to 27%
by quarter, 24.2% on average over the 13 quarters (23.5% by square).**
[confirmed for this archive] The table above counts each 0.25 degree square alike; squares shrink
toward the poles and border squares hold only part of a country. Rerun on 19 Dec 2026
(code review) over all 176 countries on the live archive: every square share came out
identical to the committed ledgers, and the land-weighted shares are in the
`area_share_below_minimum` column of `ledger.csv` and `../ledger.csv`, with the world
total in `global_by_area.csv` (rebuild it with `scripts/global_share.py`).

| Quarter | By square (above) | By land |
|---|---|---|
| 2022 Q1 | 25.5%, 34.4 million km², 26 countries | 26.5%, 35.8 million km², 27 countries |
| 2023 Q4 | 23.5% | 24.1% |
| 2025 Q1 | 21.2% | 22.0% |

The rise comes mostly from Russia and Canada, whose dark land lies in their larger,
southern squares; Canada crosses 25% (20.8% by square, 25.2% by land). The second
archive (NASA's ASF) moves less: 28.0% to 28.2% in 2022 Q1 (175 countries).

Russia is about a third of that dark area: 60 to 64% of the country got fewer than
three passes a quarter for 13 quarters, from 2022 Q1 to 2025 Q1, against 3 to 4% in
2021 (64 to 67% weighed by land; 19 Dec 2026). Moscow kept coverage; Novosibirsk, Russia's third city, had none from 2022 to
2024 in either archive. Russia's gap starts in the quarter that both Sentinel-1B died
and Russia invaded Ukraine, so the archive alone cannot say which mattered; one
analysis calls Russia's blank "a political gap, not operational" [unverified; Earth
Blox's reading]. Without Russia, about 18% of the remaining land was dark. The United
States kept coverage (1 to 6% dark).

Every quarter is in `global.csv`. "Share of land dark" weights each country's dark
share by its area on the ellipsoid (from the outline), so Russia and Australia count
for more than Guyana.

The gap was a set of regions, not a country:

- **Southern Africa's interior:** Angola, Namibia, Botswana, Zimbabwe, Zambia.
- **The eastern Sahara and the Nile:** Sudan, Chad, Libya, Egypt, Algeria, South Sudan.
- **Central South America:** Paraguay, Bolivia, Venezuela, Guyana, eastern Colombia,
  northern Argentina (to 2023).
- **Northern and central Asia:** most of Russia, Kazakhstan, Mongolia, North Korea.
- **Australia's interior,** and a few small islands (the Falklands, the Solomon
  Islands, New Caledonia in 2022).

Spells for the 140 countries are in `spells.csv` and `LEDGER.md`; the crisis countries'
are in `../spells.csv`.

## Europe first, as stated

ESA said in November 2022 that it adjusted Sentinel-1A's plan "to some extent only",
"giving priority to Copernicus Services and Participating States to the Copernicus
programme". The ledger shows that rule held: across all 27 EU countries plus Norway,
Iceland, Britain and Switzerland (Malta is too small for the outline file), not one
grid cell went dark in any of the 13 quarters from 2022 Q1 to 2025 Q1. That is 390
country-quarters at 0%. Europe's neighbours stayed covered too: Ukraine, Belarus,
Turkey, the Balkans, the Caucasus, Israel and Tunisia at 0%, Morocco at most 3.5%.
[confirmed for this archive]

## The one-satellite map, before and after (17 December 2026)

Sentinel-1 has flown alone twice: Sentinel-1A before Sentinel-1B's data opened on 26
September 2016, and Sentinel-1A again from Sentinel-1B's failure (23 December 2021)
until Sentinel-1C in spring 2025. ESA's mission manager described the second plan as
"tuned to preserve time series worldwide", "compared to 2016" (FRINGE 2023, slide 8;
access ledger entry 18c). So the same ledger was run for the first half of 2016 and set
beside 2023 (`scripts/one_satellite.py`, table `one_satellite.csv`).

**The one-satellite plan of 2023 reached more countries than 2016's, but it left the
land outside it with nothing, where 2016's still glanced at it.** [confirmed for this
archive] With one satellite in the first half of 2016, 37% of the land of 175 countries
got fewer than three passes a quarter; with two, in 2019 to 2021, 1.5%; with one again
in 2023, 24%. But land with no pass at all was 20% in early 2016 and 23% in 2023. In 2016
much of the "dark" land still got one or two images a quarter; in 2023 almost all of it
got none.

| Country | Fewer than three passes: 2016 H1 / 2019–21 / 2023 | No pass at all: 2016 H1 / 2023 |
|---|---|---|
| Sudan | 89% / 1% / 83% | 22% / 82% |
| Angola | 92% / 3% / 86% | 40% / 86% |
| Chad | 80% / 0% / 46% | 2% / 46% |
| Libya | 87% / 1% / 71% | 47% / 71% |
| Venezuela | 33% / 0% / 54% | 11% / 54% |
| Russia | 50% / 7% / 63% | 43% / 62% |
| North Korea | 0% / 0% / 58% | 0% / 29% |
| DR Congo | 85% / 1% / 1% | 46% / 1% |
| India | 42% / 1% / 0% | 20% / 0% |
| Mali, Niger, Mauritania, Somalia | 53–81% / 0–1% / 0–3% | 0–37% / 0–3% |

- **Regular coverage grew.** Twelve countries more than a quarter dark in early 2016
  were under 10% dark in 2023, among them India, DR Congo, Mali, Niger, Mauritania and
  Somalia. In the Sahel the regular plan was widened up to Sudan's western neighbours
  and stopped there. Who decided each addition, and why, is not in anything I have
  read. [unverified]
- **Everywhere else, the occasional look stopped.** The largest areas that went from
  some images to none are Russia, Sudan, Angola, Chad, Argentina, Kazakhstan, Mongolia
  and Venezuela. In early 2016 about four fifths of Sudan got at least one image a
  quarter; in 2023 about four fifths got none. [confirmed for this archive]
- **North Korea is the only country that went from covered to dark.**
- **What this changes.** Sudan was never inside a one-satellite plan, so it was not cut
  from one in 2022. But the 2022 plan was not simply 2016's again: it widened regular
  coverage and dropped the background passes that had still reached Sudan in 2016.
  For a country at war, an image or two a quarter is the difference between some
  record and none. [likely]
- **How this was caught.** The first version of this section, merged earlier on 17
  December, compared only the fewer-than-three measure and said Sudan was about as
  dark in 2016 as in 2023. Rerunning with the no-pass measure, as a retrospective
  check, showed that was true of the regular plan and not of what Sudan actually got.
  `docs/critique.md` item 45.
- **Limits.** One archive (Microsoft's); the 2016 numbers have not been checked in NASA's
  copy. Early 2016 was Sentinel-1A's second year, so its plan may still have been
  growing. Country shares, not maps.

## Capitals that went dark, checked in two archives

Planetary Computer counts standard (GRD) images; NASA's ASF counts every product type,
raw included, so its numbers run several times higher for the same passes.

| City | GRD images, 2021 | 2022 to 2024 (Planetary Computer) | 2022 to 2024 (ASF, all products) |
|---|---|---|---|
| Luanda, Angola | 27, all Sentinel-1B | 0 | 0 |
| Astana, Kazakhstan | 22, all Sentinel-1B | 0 | 0 |
| Ulaanbaatar, Mongolia | 45, all Sentinel-1B | 2 (both 2024) | 16 |
| Novosibirsk, Russia | 25, all Sentinel-1B | 0 | 0 |
| Windhoek, Namibia | 54, all Sentinel-1B | 66 | 222 in 2023 alone |

Luanda, a city of millions, had no free radar data at all for three years. Windhoek is
the counter-example: it was Sentinel-1B only in 2021, and Sentinel-1A picked it up.
Being covered only by the dead satellite made a place likely to go dark, not certain.
[confirmed, 16 December 2026; city-level points only]

## The second archive (NASA's ASF), 16 December 2026

The workflow's `world` job ran every one of these countries in NASA's ASF archive too,
in six parallel parts, with reruns for parts that hit NASA gateway errors. 138
countries (94 million km², everything here but Russia and North Korea) are now in both.

- **They agree.** Over those 138 countries the area-weighted dark share in the gap
  quarters averages 18.1% in Planetary Computer and 19.4% in ASF. ASF reads 0.6 to 2
  points darker in every gap quarter. [confirmed]
- **The difference is the polar radar mode.** Almost all of it comes from Greenland,
  Canada and the French Southern and Antarctic Lands, where Planetary Computer's
  catalogue also holds Extra Wide (EW) images and the ASF search asks only for the
  Interferometric Wide (IW) mode used for damage mapping. Leave those three out and the
  two archives are within about a point in every gap quarter. So "nearly a quarter" is,
  if anything, low for IW. [confirmed]
- **Fiji and Brazil.** Fiji first read a quarter dark in every quarter in ASF; the cause
  was footprints that cross the date line, fixed in `catalogue.split_at_date_line`, and
  Fiji now agrees in every quarter. Brazil first failed on repeated gateway errors; a
  failing month is now split and asked again, and Brazil agrees in every quarter.
  [confirmed]
- **Russia: darker still in the land mode.** Russia is now in both (139 countries,
  111 million km²). Before the gap the archives agree on Russia (4.0% dark in both in
  early 2021). In the gap quarters, 60 to 64% of Russia was dark in Planetary Computer
  and 76 to 79% in ASF. The difference is the same polar mode: over Arctic Siberia,
  Planetary Computer holds 149 IW and 49 EW scenes for the third quarter of 2021 and
  only 11 EW scenes, no IW, for the third quarter of 2023; over central Siberia, 327 IW
  scenes against none. So the Arctic coast was seen only in the coarse sea-ice mode. In
  the mode used to map damage on land, about four fifths of Russia went without.
  [confirmed for the scene counts; the share in two archives]
- **With Russia.** Over all 139 countries, the gap-quarter dark share averages 24.8% in
  Planetary Computer and 28.3% in ASF. [confirmed]
- **Land mode, like for like (16 December 2026).** `gapwatch ledger --source
  sentinel-1-iw` now asks Planetary Computer for IW scenes only. Recounted that way,
  Russia, Canada and Greenland match ASF within about a point in every quarter of
  2021 to 2025 (Russia 77 to 79% dark in the gap in both, Canada 28 to 33% against 13 to
  21% counting every mode, Greenland about a quarter in both). Over the 139 countries
  the gap-quarter dark share is 28.7% in Planetary Computer's land mode and 28.3% in
  ASF. So the difference between the archives was the mode, not the catalogues, and in
  the mode that matters for damage mapping the hole was more than a quarter of the land.
  Tables: `land_mode_global.csv`, `land_mode_countries.csv`. [confirmed in two archives]
- **One place the archives still disagree.** For the French Southern and Antarctic Lands
  (about 8,000 km² of islands), Planetary Computer lists about 50 IW scenes a quarter and
  ASF a handful of passes, so ASF reads it fully dark in some gap quarters. South Korea,
  Bolivia, Namibia and Western Sahara differ by 5 to 16 points in one quarter or more.
  These are archive listing differences, not mode, and are not yet explained.
  [unverified cause]
- **Still missing.** North Korea gets a server error from NASA's search even one day at
  a time, so it is left out of ASF (0.1% of the land).

## Why it matters for the Sudan work

Sudan's blind spot (`../../../sudan_radar/docs/radar_blind_spot.md`) was one piece of
this. Sudan was among the darkest large countries (83% of it in 2023, close to Angola's
86% and darker than Russia's 63%), and it was the one with the largest war. What is still true: the Sahel's other
conflicts (Mali, Burkina Faso, Niger) kept coverage, and nobody added Sudan back once
the war started. What was wrong: earlier notes called the gap Sudan-specific. It was not.

## Limits

- The country shares here are Planetary Computer's; the second archive agrees within
  about a point outside the polar EW places (above), and within about half a point
  overall once both count the land mode only. North Korea is not in the second archive.
- Natural Earth 1:110m outlines are coarse. Small islands get few cells, so a 100%
  share for the Falklands is a handful of cells.
- Grid cells are 0.25 degrees, so a cell near the poles covers less ground than one at
  the equator. Within a country this matters little; the global share above uses
  country areas for that reason.
- 2022 Q1 is darker than the quarters after it nearly everywhere, the same transition
  seen in the crisis ledger (`../README.md`).
- Antarctica is not counted.

## Files

- `ledger.csv`: one row per country and finished quarter, the same columns as `../ledger.csv`.
- `spells.csv`, `LEDGER.md`: dark spells for these 140 countries.
- `global.csv`: all 176 countries together, one row per quarter.
- `one_satellite.csv`: per country, the mean dark share in the first half of 2016, 2019 to 2021 and 2023, with its area.
- `provenance.json`: every catalogue search, without its search box.
