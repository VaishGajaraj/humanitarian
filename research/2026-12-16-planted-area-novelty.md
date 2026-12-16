# Novelty check: radar estimates of planted farmland in Sudan's rain-fed belt

16 December 2026. Labels: confirmed (read at the source), likely, unverified.

## Question

Can free radar tell whether rain-fed fields in Darfur and Kordofan were planted in
each rainy season since the war began in April 2023, and is anyone already doing it?

## What already exists

| Who | What | Sensors | Area | Label |
|---|---|---|---|---|
| FAO, "A remote sensing assessment of cultivated cropland area in the Sudan during the summer season" (30 June 2025) | Cultivated area each summer season 2018 to 2024: down 14.6% in 2023, then 19.1 million ha in 2024, 6.4% above the 2018 to 2022 baseline | Not named on the summary page: "biomass productivity data, agricultural indices, rainfall patterns, and high-resolution imagery". The full report could not be opened from this machine | Whole country; whether results are given by state is not stated on the summary page | confirmed (summary page only) |
| FAO, "Geospatial assessment of cultivated cropland extent in the Sudan" and a Sept 2023 geospatial assessment on the Food Security Cluster site | Earlier editions of the same work | Not read; the documents would not open | Sudan | unverified |
| World Vision, *The Hollowed Earth* (July 2026) | About 40,000 km² of farmland degraded since April 2023 | "High-resolution satellite imagery"; sensors not named in the press release | Agricultural zones | confirmed (press release only) |
| Al Jazeera (May 2026) | NDVI decline in the Gezira, Rahad and Suki schemes under RSF control | Sentinel-2, Planet | Irrigated schemes in Gezira, Sennar, Gedaref, Khartoum | confirmed |
| IFPRI working paper 23 (2025) | Greater Khartoum: cultivated area down 22%, centre-pivot land down 87%, NDVI down 36% | Satellite imagery, sensor not named on the summary page | Greater Khartoum | confirmed (summary page) |

No radar-based estimate of planted area in Darfur or Kordofan since 2023 was found
(likely; searches on 16 December 2026, standard and extended).

## What this changes

The roadmap called this avenue likely new. It is narrower than that. FAO already
estimates cultivated area for the whole country every summer, so a radar estimate
would not be the first number. What would be new:

1. **A check of the existing estimates where they are weakest.** Conflict areas in
   the rainy season are where optical and productivity-based methods are most
   exposed to cloud and to natural grass greening like a crop. A pre-registered test
   of whether radar agrees with FAO's direction of change, by state, fits the niche:
   testing whether a free data source works.
2. **Locality-level timing.** Radar can show when ground was ploughed (a coherence
   drop at sowing) rather than only how green it became. Whether planting happened
   at all in a given season is the early famine signal.

## Known difficulties

- Natural grass and shrubs green up in the same rains, so a rise in backscatter alone
  does not mean a crop. Coherence loss from ploughing, and the shape of the season's
  backscatter curve, are the better candidates. (likely, from general radar
  agriculture work; not yet checked against Sahel studies)
- Ground truth is thin: FAO's crop assessment missions could not reach much of
  Darfur and Kordofan. FEWS NET and FAO reports are the reference, at state level.
- Sentinel-1 coverage over Sudan was thin from 2022 until Sentinel-1C. The coverage
  probe answers how thin.

## Decision

Keep it as the next avenue, reframed as "does radar agree with the existing
cultivated-area estimates in conflict areas, and can it date planting?". Before
building: read the FAO report itself on a machine that can reach openknowledge.fao.org,
and look for published Sentinel-1 cropland work in the Sahel to reuse rather than
reinvent.
