# Free radar coverage ledger

Sentinel-1 GRD footprints from Microsoft Planetary Computer STAC (sentinel-1-grd), read 2026-12-16T07:33:01Z. Grid 0.25 degrees. A cell is dark in a quarter if it got fewer than 3 distinct passes over its centre. A spell is a run of quarters in which at least 25% of a country's cells were dark.

Counts are of catalogued products in one archive. A country with no spell can still have dark strips smaller than the threshold.

## Dark spells

| Country | From | To | Quarters | Worst share dark |
|---|---|---|---|---|
| Falkland Islands (FLK) | 2022 Q1 | 2025 Q2 | 14 | 100% |
| Mongolia (MNG) | 2022 Q1 | 2025 Q2 | 14 | 82% |
| Solomon Islands (SLB) | 2022 Q1 | 2025 Q1 | 13 | 100% |
| Angola (AGO) | 2022 Q1 | 2025 Q1 | 13 | 89% |
| Paraguay (PRY) | 2022 Q1 | 2025 Q1 | 13 | 89% |
| Namibia (NAM) | 2022 Q1 | 2025 Q1 | 13 | 84% |
| Zimbabwe (ZWE) | 2022 Q1 | 2025 Q1 | 13 | 83% |
| Botswana (BWA) | 2022 Q1 | 2025 Q1 | 13 | 81% |
| Russia (RUS) | 2022 Q1 | 2025 Q1 | 13 | 64% |
| Bolivia (BOL) | 2022 Q1 | 2025 Q1 | 13 | 61% |
| Kazakhstan (KAZ) | 2022 Q1 | 2025 Q1 | 13 | 60% |
| Venezuela (VEN) | 2022 Q1 | 2025 Q1 | 13 | 60% |
| Egypt (EGY) | 2022 Q1 | 2025 Q1 | 13 | 56% |
| Algeria (DZA) | 2022 Q1 | 2025 Q1 | 13 | 53% |
| Zambia (ZMB) | 2022 Q1 | 2025 Q1 | 13 | 50% |
| Australia (AUS) | 2022 Q1 | 2025 Q1 | 13 | 42% |
| North Korea (PRK) | 2022 Q2 | 2024 Q2 | 9 | 61% |
| Guyana (GUY) | 2022 Q1 | 2023 Q4 | 8 | 58% |
| Vanuatu (VUT) | 2019 Q1 | 2020 Q2 | 6 | 30% |
| Argentina (ARG) | 2022 Q1 | 2023 Q1 | 5 | 30% |
| New Caledonia (NCL) | 2022 Q1 | 2022 Q2 | 2 | 100% |
| South Korea (KOR) | 2023 Q4 | 2023 Q4 | 1 | 28% |
| Mongolia (MNG) | 2020 Q2 | 2020 Q2 | 1 | 28% |
| Peru (PER) | 2022 Q1 | 2022 Q1 | 1 | 27% |

Full table: `ledger.csv` (one row per country and quarter).
