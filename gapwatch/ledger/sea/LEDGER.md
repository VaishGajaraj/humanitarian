# Free radar coverage ledger

Footprints from Microsoft Planetary Computer STAC (sentinel-1-grd), read 2026-12-19T04:45:31Z. Grid 0.25 degrees. A cell is dark in a quarter if it got fewer than 3 distinct passes over its centre. A spell is a run of quarters in which at least 25% of a country's cells were dark.

Counts are of catalogued products in one archive. A country with no spell can still have dark strips smaller than the threshold.

## Dark spells

| Country | From | To | Quarters | Worst share dark |
|---|---|---|---|---|
| Paracel Islands area (Z-PAR) | 2019 Q1 | 2026 Q3 | 31 | 100% |
| Solomon Islands waters (Z-SLB) | 2019 Q1 | 2026 Q3 | 31 | 99% |
| Guam and Northern Marianas waters (Z-GUM) | 2019 Q1 | 2026 Q3 | 31 | 96% |
| Spratly Islands area (Z-SPR) | 2019 Q1 | 2026 Q3 | 31 | 79% |
| East of Taiwan (Z-ETW) | 2019 Q1 | 2026 Q3 | 31 | 73% |
| South China Sea (Z-SCS) | 2019 Q1 | 2026 Q3 | 31 | 55% |
| Andaman Sea (Z-AND) | 2019 Q1 | 2026 Q3 | 31 | 41% |
| Palau waters (Z-PLW) | 2019 Q1 | 2025 Q1 | 25 | 100% |
| East China Sea (Z-ECS) | 2019 Q1 | 2025 Q1 | 25 | 68% |
| Luzon Strait (Z-LUZ) | 2019 Q1 | 2022 Q2 | 14 | 62% |
| Sea of Japan (Z-JAP) | 2022 Q1 | 2025 Q2 | 14 | 56% |
| Korea Strait (Z-KST) | 2022 Q1 | 2025 Q1 | 13 | 44% |
| East China Sea (Z-ECS) | 2025 Q3 | 2026 Q3 | 5 | 38% |
| Yellow Sea (Z-YEL) | 2023 Q3 | 2024 Q2 | 4 | 36% |
| Palau waters (Z-PLW) | 2026 Q2 | 2026 Q3 | 2 | 44% |
| Taiwan Strait (Z-TWS) | 2022 Q1 | 2022 Q2 | 2 | 37% |
| Yellow Sea (Z-YEL) | 2022 Q3 | 2022 Q3 | 1 | 29% |
| Luzon Strait (Z-LUZ) | 2026 Q3 | 2026 Q3 | 1 | 28% |
| Sea of Japan (Z-JAP) | 2026 Q1 | 2026 Q1 | 1 | 27% |

Full table: `ledger.csv` (one row per country and quarter).
