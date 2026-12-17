# Crisis countries dark to free radar and to open flight tracking

Descriptive, not pre-registered. Method and thresholds: scripts/overlap_radar.py.

Quarters joined: 2024Q1 to 2026Q3 (11), 36 crisis countries, 396 country-quarters.

Radar dark (25% or more below the minimum): 22 country-quarters.
Of those, also dark to flight tracking: 22.
For scale, flight tracking alone was dark in 370 of all 396 crisis country-quarters, so overlap with radar is expected; the finding is which countries and quarters, not that the two coincide.
Dark to both at the stricter 50% reading: 10.

## Dark to both, by country

| Country | Quarters dark to both | Radar dark share (range) | Flight dark share (range) |
|---|---|---|---|
| Libya | 2024Q1 to 2025Q1 (5) | 0.70 to 0.71 | 0.97 to 1.00 |
| Sudan | 2024Q1 to 2025Q1 (5) | 0.82 to 0.82 | 1.00 to 1.00 |
| South Sudan | 2024Q1 to 2025Q1 (5) | 0.30 to 0.40 | 1.00 to 1.00 |
| Chad | 2024Q1 to 2025Q1 (5) | 0.46 to 0.46 | 1.00 to 1.00 |
| Colombia | 2024Q1 to 2024Q2 (2) | 0.29 to 0.29 | 0.94 to 1.00 |

## Radar dark but judged by flight tracking

None: every radar-dark country-quarter was also dark to flight tracking.

## Reading this

Dark to flight tracking mostly means nothing measurable was heard there, which in these countries is chiefly a lack of volunteer receivers, and partly that few aircraft fly there at all. It can also be interference strong enough to remove positions (see FINDINGS.md, Limits). Dark to radar means Europe's free Sentinel-1 satellites looked fewer than three times in the quarter. The two are independent systems, so a country dark to both had neither free view in that quarter. Other views existed: commercial satellites, NISAR from late 2025, optical Sentinel-2 on clear days, and paid flight-tracking feeds. This says only what was free and open.
