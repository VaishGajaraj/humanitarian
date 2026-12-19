# Where nothing free saw, 2022 to 2024

When the Sentinel-1B radar satellite failed in December 2021, nearly a quarter of the
world's land lost regular free radar (see [`../world/`](../world/)). Radar is the free
record that works in all weather, but it is not the only free one. Sentinel-2, Europe's
free camera ("optical") satellites, photographs the same land every few days, and where
the sky is clear those pictures do much of what radar does. So this folder asks a narrower
question than the radar ledger: in the countries radar missed, how much land had **no free
look of either kind**?

For each country and quarter (three-month period), `blind.csv` gives three shares of
0.25 degree squares (about 28 km across):

- **radar_dark**: fewer than 3 Sentinel-1 passes in the quarter.
- **optical_dark**: fewer than 3 days with a Sentinel-2 scene of at most 30% cloud.
- **blind**: both at once. Nothing free looked at this ground 3 times in the quarter.

Country level only: codes, counts and shares. No square is named or mapped.

Counted (16 Dec 2026), 2022 to 2024: Angola, Algeria, Australia, Bolivia, Botswana,
Brazil, Chad, Colombia, Egypt, Guyana, Kazakhstan, Libya, Mongolia, Namibia, North Korea,
Paraguay, Russia, South Sudan, Sudan, Venezuela, Zambia and Zimbabwe, with Gabon and
Suriname as controls (comparison countries).

## What it shows

**Deserts were seen; the wet tropics were not.** Sudan, Chad, Libya, Egypt, Algeria,
Namibia, Botswana and Paraguay lost most of their radar, but clear camera pictures kept
coming, so almost none of their land was blind: under 1% in most quarters, and 4% at
worst for Sudan (rainy season 2022). Where clouds sit for months, losing radar left real
holes. At their worst quarter from 2022 to 2024, 56% of Guyana (2023 Q2), 42% of Venezuela
(2024 Q2), 33% of Angola (2023 Q1), 28% of Colombia (2022 Q2) and about a fifth of
Zimbabwe and Zambia (2023 Q1) had no free look of either kind
[confirmed for this archive and these thresholds]. Colombia and Venezuela had some blind ground in every one of the 12
quarters.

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
was up to 15% blind in five quarters of 2022 and 2023.

**What this changes for the Sudan story.** Sudan's war was not unseen: free camera
pictures covered almost all of it, even in the rainy season. What was lost there was the
all-weather, day-and-night record and the radar methods built on it. The places where the
loss left ground truly unwatched are elsewhere.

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
gapwatch blind --watchlist <watchlist> --areas GUY,VEN --from-year 2022 --to-year 2024 \
    --local gapwatch/local --out gapwatch/local/blind
```
