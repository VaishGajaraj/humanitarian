# Conflict deaths under the radar hole (17 December 2026)

**Worldwide, only 1 to 3% of recorded conflict events, and 1 to 7% of their deaths, happened
where free radar was dark, while nearly a quarter of the world's land was dark by the same
rule. Sudan is the exception: 91% of its recorded conflict deaths in 2024 fell where free
radar took fewer than three looks that quarter, and Sudan alone holds 85% of all dark deaths
from 2022 to 2024.** [confirmed for this event list and this archive]

So the Sentinel-1 gap of 2022 to early 2025 mostly fell on places where little fighting was
recorded. Where war and the gap did overlap, it was almost entirely Sudan.

## Method

- **Events:** UCDP Georeferenced Event Dataset, version 26.1 (`ucdp.uu.se`, downloaded
  17 December 2026), 2021 to 2025. 121,587 events read. Events whose location is only a
  region or a whole country (`where_prec` above 3, 18,444 events) are left out, because their
  square would be a guess. 8,029 more fall outside every Natural Earth 110m country outline
  (mostly at sea or on coasts the coarse outlines cut) and are left out too.
- **Deaths:** UCDP's best estimate per event (`best`).
- **Dark:** each event is judged at its own position: fewer than 3 Sentinel-1 scenes in the
  Microsoft Planetary Computer archive (`sentinel-1-grd`) covering that point in the event's
  quarter. That is the same rule as the gapwatch ledgers (one look a month).
- **Out of git:** the event file and every event position stay in the git-ignored `local/`
  folder. Only counts per country and year are here.
- **Run:** six parts, every country searched, no search failures (`meta.json`); joined with
  `gapwatch exposure-merge`.

## World, per year

| Year | Countries | Events | Dark events | Deaths | Dark deaths |
|---|---|---|---|---|---|
| 2021 | 73 | 14,580 | 11 (0.1%) | 85,174 | 65 (0.1%) |
| 2022 | 72 | 17,086 | 357 (2.1%) | 102,559 | 1,266 (1.2%) |
| 2023 | 70 | 21,867 | 322 (1.5%) | 97,919 | 2,575 (2.6%) |
| 2024 | 68 | 23,027 | 696 (3.0%) | 86,021 | 5,861 (6.8%) |
| 2025 | 66 | 18,554 | 259 (1.4%) | 142,460 | 6,028 (4.2%) |

Without Sudan, the dark share of deaths is 0.9% (2022), 0.3% (2023), 0.3% (2024) and 0.0%
(2025).

For comparison, over 2022 Q1 to 2025 Q1, 23.5% of the world's land outside Antarctica got
fewer than three free radar looks a quarter, and 21.9% got none (`../world/`). The two numbers measure
different things (share of events against share of land), so read the gap between them as
"conflict mostly happened where radar kept looking", not as a precise ratio.

## Sudan, per year

| Year | Events | Dark events | Deaths | Dark deaths |
|---|---|---|---|---|
| 2021 | 67 | 1 | 836 | 39 (4.7%) |
| 2022 | 92 | 69 (75%) | 1,188 | 332 (28%) |
| 2023 | 367 | 232 (63%) | 14,110 | 2,355 (17%) |
| 2024 | 645 | 589 (91%) | 6,224 | 5,607 (90%) |
| 2025 | 666 | 246 (37%) | 74,206 | 6,000 (8%) |

- **2023 is lower than its events suggest because West Darfur was not dark.** The deadliest
  West Darfur quarters (April to June and October to December 2023, about 10,400 recorded
  deaths together) got at least three looks, while Khartoum, Gezira and North and South
  Kordofan were dark through the second to fourth quarters. [confirmed for this archive; that
  the looks came from passes planned over neighbouring Chad is likely, not checked]
- **2025** includes the first quarter, before Sentinel-1C began imaging Sudan again in April
  2025. The deaths recorded later in 2025 fell where radar was looking again.

## Other countries with dark deaths, 2022 to 2024

| Country | Dark deaths | Of all deaths |
|---|---|---|
| Central African Republic | 399 | 26% |
| Yemen | 241 | 6% |
| Brazil | 192 | 3% |
| Argentina | 139 | 85% |
| Colombia | 98 | 6% |
| Mozambique | 94 | 7% |
| Chad | 81 | 21% |
| South Sudan | 53 | 4% |

Ukraine, Gaza and Israel, Syria, Somalia, Mali, Ethiopia and Afghanistan had no dark events at
all. Nigeria, Burkina Faso and Myanmar had a handful, all in 2024. Russia had 10 of 3,508.

Argentina's 132 events in 2022 are all dark, and they are one case: UCDP records them as
one-sided violence by the Los Monos gang against civilians, all in Rosario department of
Santa Fe province. Rosario is a city the people ledger already found dark in 2022, and there
the radar image itself had no data at the city on every date checked, so the dark count is
right and not an outline error (`../people/README.md`, "The second archive"). [confirmed]

## Caveats

- UCDP records what reached its sources. A place nobody reported from has no events, so this
  can't count fighting that was both unrecorded and unseen.
- UCDP's 2025 data are its first release for that year and may change.
- One archive only. The NASA archive (ASF) agreed with this one closely on the country
  ledgers, but this event count has not been repeated there.
- Events are judged at their own point. A point near a swath edge can fall either way, so a
  single country-year with few events can move; the totals above rest on thousands of events.

Files: `exposure.csv` (country, year), `totals.csv` (per year), `meta.json` (settings and
left-out counts).
