# Does the open fire record see the 2003-04 Darfur burnings? (amendment 8)

Fire-spotting satellites are often used to find and count burned villages. This page
checks how many of the villages the US government confirmed destroyed in Darfur, Sudan,
in 2003 and 2004 show up in MODIS, the main open fire record that reaches back that
far. MODIS (Moderate Resolution Imaging Spectroradiometer) is a NASA sensor flown on two
satellites, Terra and Aqua, that flags hot spots such as fires.

Run 19 December 2026. The test was pre-registered (fixed in writing) the same day
before any MODIS data for 2000 to 2004 was read (`preregistration.md`, amendment 8,
commit a595057 on branch `plan/darfur-fire-2003`). Code:
`scripts/darfur_2003_fire.py`. Village names and positions stay in `local/`; only
whole-Darfur rates are reported here.

## Short answer

**The MODIS fire record holds about one in four of the burnings the US government
confirmed in Darfur in 2003 and 2004.** Of 1,484 villages the State Department lists as
destroyed in those years, 25% had a MODIS fire detection within 1 km at any time in the
two years (95% interval 18% to 33%), against 2.5% of 3,439 villages it lists as
undamaged in the same areas. The record does see the war: both pre-registered tests
pass. But about three quarters of confirmed burnings left no trace in it.
[likely: one fire record, one test set; positions are approximate]

## The test set

The test set is the US State Department's "Darfur Damaged and Destroyed Villages" list
(Office of the Geographer, Humanitarian Information Unit, December 2010; Humanitarian
Data Exchange, public domain). It covers February 2003 to December 2010 and classes each
village as destroyed, damaged or no damage, with a year or year range. Its metadata
describes the method only as conservative, keeping "damage and destruction about which
there is a high degree of confidence", and names no fire product. So unlike every open
list of the 2024 burnings, it was most likely not built from fire detections. That is
what makes it the test set the 2024 work lacked (`fire_flags.md`). [likely: the method
is not published in more detail; unverified]

| Set (amendment 8) | Villages |
|---|---|
| Destroyed, year range within 2003-04 | 1,484 |
| Damaged, year range within 2003-04 | 203 |
| No damage, in a 0.5 degree cell with a destroyed village | 3,439 |
| No damage elsewhere (left out) | 2,208 |

The destroyed villages fall in 52 half-degree cells (squares of the map grid). The
uncertainty ranges below come from re-drawing those cells, not single villages, because
nearby villages share weather, smoke and satellite passes.

## Results

Data: the MODIS daily fire mask from Terra and Aqua, collection 6.1, 340 eight-day files
from Planetary Computer (Microsoft's free data archive), none failed. Fire classes 7 to
9 count as a flag; a pixel counts when its centre is within 1 km of the village point.

| Measure | 2003-04 |
|---|---|
| Destroyed villages with a fire flag | 25.0% (17.5% to 33.1%) |
| Undamaged villages, same areas | 2.5% |
| Damaged villages | 18.2% |
| **H8a**, destroyed minus undamaged | **22.5 points (15.6 to 30.0): pass** (mark: 15 points, lower end above 0) |

| Terra only, destroyed villages | Rate |
|---|---|
| 1 Mar 2000 to 28 Feb 2002, before the war | 2.4% |
| 2003-04 | 13.1% |
| **H8b**, war minus pre-war | **10.6 points (6.2 to 15.6): pass** (mark: 10 points, lower end above 0) |

H8a asks whether destroyed villages were flagged more often than undamaged ones. H8b
asks whether destroyed villages were flagged more often during the war than before it,
using Terra alone. The undamaged villages moved
little between the two periods on Terra (0.8% to 1.3%), so the rise is not a change in
background burning.

Reported without a pass mark:

| Destroyed villages by | Villages | Flagged |
|---|---|---|
| Year 2003 | 589 | 29% |
| Year 2004 | 761 | 24% |
| Range 2003/2004 | 134 | 12% |
| Size, fewer than 75 structures | 308 | 15% |
| Size, 75 to 149 | 229 | 21% |
| Size, 150 or more | 402 | 39% |
| Size not given | 545 | 22% |

Size cuts are the terciles (thirds) of the list's upper estimate of structures.

**Exploratory, not pre-registered: a 2 km radius.** The list's positions are not
guaranteed, so the radius was doubled as a check. Destroyed villages flagged rise to
38% (28% to 48%), undamaged to 6.8%; the difference is 31 points (22 to 40). Even with a
generous radius, more than six in ten confirmed burnings have no MODIS fire nearby.

## What it means

- **For anyone counting past atrocities from fire data.** A count of burned villages
  built from the open MODIS record alone would hold roughly a quarter of what the US
  government confirmed for Darfur's worst years: more for big villages, fewer for small
  ones. Fire data finds burnings; it does not count them.
- **For the 2024 numbers.** In 2024 the same MODIS product flagged 5 of 55
  Yale-confirmed burnings (9%) and VIIRS 31 of 55 (56%). VIIRS (Visible Infrared Imaging
  Radiometer Suite) is a newer, sharper fire sensor. But those 2024 sets were partly
  found with fire data, so 56% is an upper bound (`fire_flags.md`). Here the set was
  most likely not found with fire data and MODIS still reaches only 25%. That supports
  reading the 2024 VIIRS rate as flattered by how its set was built, though VIIRS
  (375 m, from 2012) cannot be tested on 2003-04.
- **Why so many are missed.** A village fire burns for hours. MODIS passes up to four
  times a day at 1 km and needs a fire hot and large enough to lift a whole 1 km pixel.
  Small, quickly burning thatch villages fit that description. The size gradient (15% to
  39%) is what that explanation predicts. [likely]

## Weak points

- The list's method is described only in a few lines of metadata. If its analysts used
  fire detections to find villages, the 25% is an upper bound, like the 2024 rates.
- Undamaged villages carry no date; they may have been checked in any year to 2010.
- A destroyed village could have burned before 2003 (some attacks were reported in 2002)
  or after the year range given, which would lower its chance of a flag inside 2003-04.
- One fire product. NASA's FIRMS archive (Fire Information for Resource Management
  System) of the same MODIS detections (MCD14ML, point locations) was not used; it
  should agree, since it comes from the same algorithm.
- Village points, not outlines. The 2 km check bounds how much position error matters.

## Reproduce

```
python sudan_radar/scripts/darfur_2003_fire.py prepare --csv sudan_radar/local/darfur2003/villages_2010.csv
python sudan_radar/scripts/darfur_2003_fire.py scan
python sudan_radar/scripts/darfur_2003_fire.py summary
```

The CSV is the Humanitarian Data Exchange resource
"Sudan_Darfur_DamagedDestroyedVillages_2010Dec_HIU.csv" (dataset
`darfur-damaged-and-destroyed-villages`), saved under `local/`.
