# Free radar coverage ledger

Sentinel-1 GRD footprints from Microsoft Planetary Computer STAC (sentinel-1-grd), read 2026-12-16T05:45:21Z. Grid 0.25 degrees. A cell is dark in a quarter if it got fewer than 3 distinct passes over its centre. A spell is a run of quarters in which at least 25% of a country's cells were dark.

Counts are of catalogued products in one archive. A country with no spell can still have dark strips smaller than the threshold.

## Dark spells

| Country | From | To | Quarters | Worst share dark |
|---|---|---|---|---|
| Sudan (SDN) | 2022 Q1 | 2025 Q1 | 13 | 91% |
| Chad (TCD) | 2022 Q1 | 2025 Q1 | 13 | 82% |
| Libya (LBY) | 2022 Q1 | 2025 Q1 | 13 | 72% |
| South Sudan (SSD) | 2022 Q1 | 2025 Q1 | 13 | 40% |
| Colombia (COL) | 2022 Q1 | 2024 Q2 | 10 | 59% |
| Central African Republic (CAF) | 2022 Q1 | 2022 Q1 | 1 | 68% |
| Eritrea (ERI) | 2019 Q1 | 2019 Q1 | 1 | 33% |

Full table: `ledger.csv` (one row per country and quarter).
