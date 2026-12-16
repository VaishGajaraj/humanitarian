# Earthquake country in the dark, 2021 to 2023

Built on 16 December 2026 with `gapwatch exposure`, run on the GEM Global Active Faults
map (public, CC BY-SA 4.0, Styron and Pagani 2020). Each mapped fault was cut into
pieces about a kilometre long, the pieces were summed into 0.25 degree squares, and
each square was counted once a quarter, weighted by its kilometres of fault. A square
counts as dark in a quarter when it got fewer than three Sentinel-1 passes. One archive
(Microsoft Planetary Computer). Country and year totals only: no fault trace or square
is published, though the map itself is public.

## Why

ESA's November 2022 slides say that, after Sentinel-1B failed, the remaining satellite
gave priority to Copernicus services and member states. A user on Copernicus's own
forum added that the rest of the world got coverage "on a best effort basis, with extra
focus on 'seismically active' regions" (a user's words, not ESA's). This ledger tests
the second half.

ESA had said so itself, six months earlier. Its mission manager's talk at the Living
Planet Symposium on 25 May 2022 lists the changes to Sentinel-1A's plan, all outside
Europe: "Tectonic areas and priority volcanoes, in South America, Africa and New
Zealand", Antarctic ice sheets, and small targets worldwide, with "Remaining gaps on
tectonic mask (~ 9%)" (slides 7 and 8). [confirmed: read through a page reader] So the seismic
focus was ESA's stated plan, not only a forum user's reading.

## What it shows

**Mapped active faults were under the radar hole about a third as often as land:
7.9% of fault length in 2022 and 7.4% in 2023, against about a quarter of the land of
the same 98 countries.** [confirmed in two archives]

| Year | Fault length counted | Share dark | Land of the same countries dark |
|---|---|---|---|
| 2021 | 399,000 km | 0.3% | 0.9% |
| 2022 | 399,000 km | 7.9% | 25.1% |
| 2023 | 399,000 km | 7.4% | 24.2% |

Turkey, Iran, Pakistan, Afghanistan, Japan, Italy, Greece, Nepal, Myanmar, the
Philippines, Mexico, New Zealand, India, Ecuador, Syria and Morocco had no fault length
dark in 2023. Most of the dark fault length lay in Russia (58% of its faults dark),
Mongolia (81%), Australia (43%), Venezuela (31%) and Bolivia (54%).

## What it does not show

**It does not show that earthquakes were a priority of their own.** Two controls:

- **Within each country.** If faults were dark as often as each country's land, 11.5%
  to 11.9% of fault length would have been dark. It was 7.4% to 7.9%. So about two
  thirds of the gap comes from which countries kept coverage, and a third from where
  inside a country the passes fell (China: faults 3% dark, land 15%; Kazakhstan 5%
  against 56%; Colombia 2% against 29%; Algeria and Egypt 0% against more than half).
- **Against cities.** If faults were dark as often as each country's listed
  city-dwellers (`../people/`), 6.7% of fault length would have been dark in 2023. It
  was 7.4%. Faults fared no better than cities.

The plain reading is that the remaining satellite kept watching populated and
mountainous ground near the plate boundaries and let the empty interiors go (desert,
steppe, outback, Siberia). ESA stated a seismic priority (above), and the 7 to 8% of
fault length dark here sits close to the "~ 9%" gap ESA gave for its own tectonic mask,
which is not public, so the two cannot be compared line for line. [likely] What this
count cannot do is show that the seismic priority, rather than population or
geography, is why faults fared better than land; cities fared as well. One mismatch:
ESA names Mongolia among the added tectonic areas, yet 81% of Mongolia's mapped fault
length was dark in 2023. [confirmed for both figures; why unverified]

## The second archive (NASA's ASF)

The workflow's `faults` job repeated the count in ASF (land-imaging mode only), six
parts split by country. Over the same 98 countries the share of fault length dark was
0.2% in 2021, 7.5% in 2022 and 7.2% in 2023, against 0.3%, 7.9% and 7.4% here. Only
Venezuela and Botswana (about 90 km of fault) differ by more than five points in any
year. [confirmed in two archives]

## Limits

- Only about 60% of the map's 664,000 km of fault lies inside the coarse country
  outlines used here; the rest is offshore or on coasts the outlines cut off, and is
  not counted.
- A fault is counted in the square that holds it, not along its whole surroundings, and
  the GEM map is uneven: well-mapped regions (China, the United States, the Andes) carry
  more kilometres than poorly mapped ones (much of Africa).
- The share of fault length dark is confirmed in two archives (below); the country
  shares in `countries.csv` are Planetary Computer's.

## Files

- `countries.csv`: per country and year, fault kilometres counted, kilometres dark, the
  share dark.
- `global.csv`: the same, summed.

Made with `scripts/fault_cells.py`, then `gapwatch exposure` with `--from-year 2021
--to-year 2023`, the input split into parts by country.
