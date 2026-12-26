# Where neither free radar nor clear free photos looked three times, 2022 to 2024

When the Sentinel-1B radar satellite failed in December 2021, nearly a quarter of the
world's land lost regular free radar (see [`../world/`](../world/)). Radar is the free
record that works in all weather, but it is not the only free one. Sentinel-2, Europe's
free camera ("optical") satellites, photographs the same land every few days, and where
the sky is clear those pictures do much of what radar does. So this folder asks a narrower
question than the radar ledger: in the countries radar missed, how much land got **fewer
than three looks of both kinds** in three months?

For each country and quarter (three-month period), `blind.csv` gives three shares of
0.25 degree squares (about 28 km across):

- **radar_dark**: fewer than 3 Sentinel-1 passes in the quarter.
- **optical_dark**: fewer than 3 days with a Sentinel-2 scene of at most 30% cloud.
- **blind**: both at once. Neither kind of picture covered this ground 3 times in the
  quarter. It may still have had one or two looks (see "Blind is not zero" below).

Country level only: codes, counts and shares. No square is named or mapped.

Counted (16 Dec 2026), 2022 to 2024: Angola, Algeria, Australia, Bolivia, Botswana,
Brazil, Chad, Colombia, Egypt, Guyana, Kazakhstan, Libya, Mongolia, Namibia, North Korea,
Paraguay, Russia, South Sudan, Sudan, Venezuela, Zambia and Zimbabwe, with Gabon and
Suriname as controls (comparison countries).

## What it shows

**Deserts were seen; the wet tropics often were not.** Sudan, Chad, Libya, Egypt, Algeria,
Namibia, Botswana and Paraguay lost radar over about half or more of their land, but clear
camera pictures kept coming, so almost none of their land was blind: under 1% in most
quarters, and 4.5% at worst for Sudan (rainy season 2022). Where clouds sit for months, losing radar left real
holes. At their worst quarter from 2022 to 2024, 56% of Guyana (2023 Q2), 42% of Venezuela
(2024 Q2), 33% of Angola (2023 Q1), 28% of Colombia (2022 Q2) and about a fifth of
Zimbabwe and Zambia (2023 Q1) got fewer than three looks of both kinds
[confirmed for this archive and these thresholds]. Colombia and Venezuela had some blind ground in every one of the 12
quarters.

**Blind is not zero (added 23 December 2026).** Earlier versions of this page said blind land
"had no free look of either kind". That was wrong: blind means fewer than three of each. A
fresh count with separate code (4,000 random points per country, on the live archive) gave
both numbers for the worst quarters:

| Country, quarter | Blind, this ledger | Blind, fresh count | No radar pass and no clear photo day at all |
|---|---|---|---|
| Guyana, 2023 Q2 | 56% | 61% | 47% |
| Venezuela, 2024 Q2 | 42% | 46% | 4% |
| Angola, 2023 Q1 | 33% | 34% | 4% |
| Colombia, 2022 Q2 | 28% | 28% | 8% |
| Sudan, 2022 Q3 | 4.5% | 4% | under 1% |

So only Guyana had large areas with nothing at all. In the other three, most blind land got
one or two looks, too few to follow a change. The fresh count differs by a few points
because it uses finer outlines and weighs all land alike. [confirmed for this archive]

**The far north in winter.** Russia lost radar over about 60% of its land in every
quarter, but the camera kept looking through most of the year: under 4% blind from January
to September. Each October to December it was not: 23% of Russia was blind in 2022, 19% in
2023 and 13% in 2024 [confirmed for this archive], an area of a few million square
kilometres. The likely reason is the polar night: camera satellites need daylight, and the
far north gets little of it in those months [likely]. Inland Australia, Mongolia,
Kazakhstan and North Korea lost much of their radar but stayed almost fully seen by the
camera (under 8% blind in any quarter). Brazil, which lost about 14% of its radar, never
passed 3% blind.

**The control: a cloudy country that kept radar.** Gabon's camera record was 84 to 97%
clouded out in every quarter of 2023, worse than Guyana's. Its radar was never cut, so
none of it was blind (0.2% at most from 2022 to 2024). Malaysia, Indonesia, Peru and Papua
New Guinea, also cloudy, kept their radar too (about 2% dark at most in 2023). So the radar
cut did not fall on the cloudy tropics in general. In South America it fell on the north
and the interior, and that is where blindness followed. Suriname, which lost some radar,
was 14 to 16% blind in five quarters of 2022 and 2023.

**What this changes for the Sudan story.** Sudan's war was not unseen: free camera
pictures covered almost all of it, even in the rainy season. What was lost there was the
all-weather, day-and-night record and the radar methods built on it. The places where the
loss left the least to work with are elsewhere.

## Limits (honest)

- Cloud cover is one figure for a whole scene. A square can be cloudy in a scene counted
  as clear, or clear in one left out. The camera side is approximate both ways.
- One archive (Microsoft Planetary Computer). The radar side matches NASA's archive in
  1,115 of 1,116 crisis-country quarters. The camera side has not been checked against a
  second archive.
- "Looked at" is not "watched for change". Three clear looks in a quarter is a low bar. A
  square above it can still miss a burning that happened between looks.
- Squares are equal in degrees, not in area (critique entry 20: the difference is small).
- Commercial satellites (Planet, Maxar and others) are not counted. Blind here means blind
  to free data, the data that researchers without budgets use.

## Rerun

```bash
# the 19 countries in the list of the rest of the world
gapwatch blind --watchlist gapwatch/data/world_watchlist.csv \
    --areas AGO,AUS,BOL,BRA,BWA,DZA,EGY,GAB,GUY,KAZ,MNG,NAM,PRK,PRY,RUS,SUR,VEN,ZMB,ZWE \
    --from-year 2022 --to-year 2024 --local gapwatch/local --out gapwatch/local/blind
# the five on the crisis list
gapwatch blind --watchlist gapwatch/data/watchlist.csv --areas COL,LBY,SDN,SSD,TCD \
    --from-year 2022 --to-year 2024 --local gapwatch/local --out gapwatch/local/blind
```

The exact command was not written down when the table was made on 16 December 2026; this
page gave it with a blank for the list. The command above was worked out from the
countries in the table. Run on 26 December 2026 for Guyana in 2023, it gave the same four
rows, digit for digit. A count with separate code the same day gave 34% for Angola, 29%
for Colombia, 45% for Venezuela and 63% for Guyana in their worst quarters. It uses only
squares whose centre is inside the border, which is why small Guyana moves most.
