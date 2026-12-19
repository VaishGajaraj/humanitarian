# Free radar over the Indo-Pacific and US allies (19 December 2026)

The world ledger used Natural Earth's coarse outlines, which drop most Pacific island
states, so Palau, the Marshall Islands, Tuvalu, Guam and others were in no ledger here.
This one counts 44 Indo-Pacific and allied places with the fine (10m) outlines: US treaty
allies, the three Compact of Free Association states, the Pacific Islands Forum, US
Pacific territories and the rest of East, Southeast and South Asia
(`../../data/indo_pacific_watchlist.csv`, each group with its source). Same method as the
other ledgers: the share of each place's 0.25 degree squares with fewer than three
Sentinel-1 passes over their centre in a quarter, from 2019 Q1 to 2026 Q3, Microsoft
Planetary Computer, read 19 December 2026. Shares below are the area-weighted ones
(`area_share_below_minimum`), averaged over the quarters named.

## What it shows

**Five Pacific states got no free radar at all, in any quarter since 2019, or nearly so:**
the Marshall Islands (a Compact state that recognises Taiwan), Tuvalu (recognises Taiwan),
Nauru, Niue and the Cook Islands. The archive holds no Sentinel-1 scene over them in 30 to
31 of 31 quarters. [confirmed for this archive]

**US territories and Compact states went dark when Sentinel-1B failed.** [confirmed for this archive]

| Place | Group | 2019 to 2021 | 2022 to 2024 | 2025 Q3 to 2026 Q3 |
|---|---|---|---|---|
| Guam | US territory | 75% | 100% (no scene in 11 of 12 quarters) | 0% |
| Micronesia | Compact state | 33% | 100% (no scene in any quarter) | 35% |
| Northern Mariana Islands | US territory | 9% | 69% | 1% |
| Palau | Compact state | 100% (no scene in 11 of 12 quarters) | 29% | 25% |
| Solomon Islands | Pacific Islands Forum | 0% | 97% | 0% |
| Kiribati | Pacific Islands Forum | 96% | 100% | 58% |

**On the mainland the 2022 to 2024 gap fell on North Korea (47%), Mongolia (75%), Australia
(37%) and China (12%),** and barely touched the treaty allies: Japan 1%, South Korea 7%, the
Philippines and New Zealand under 1%. Taiwan, Vietnam, Thailand and the rest of Southeast
Asia stayed fully covered. All were back near 0% by 2025 Q3. [confirmed for this archive]

## The quarterly watch

`gapwatch/scripts/watch.py` reruns this list and the sea zones for the last two years and
lists any place whose latest finished quarter crossed the dark line or moved 15 points; the
`coverage watch` workflow runs it on the 5th of January, April, July and October and puts the
list in the run's summary. First run, 19 December 2026 (2026 Q3 against 2026 Q2): the Luzon
Strait went dark (16% to 28% of its sea squares below three passes); Palau (90% to 30%) and
Palau's waters (44% to 25%) got lighter. Nothing else crossed. [confirmed for this archive]

## Checked

`tools/reproduce.py --only indo-pacific-pacific-states` reran Guam, the Marshall Islands,
Micronesia and Palau from the live archive on 19 December 2026 and matched. The Solomon
Islands, North Korea and Mongolia rows of the coarse world ledger reproduce too
(`world-asia-pacific` check). The Solomon Islands read 100% dark at the coarse outlines and
97% at the fine ones, so the earlier note that it was a small-island artefact
(`../../docs/critique.md`, entry 17) was wrong: the country was dark.

## What it does not show

- **One archive.** NASA's copy (ASF) cannot be reached from the machine this ran on. On land
  the two agreed in 1,115 of 1,116 crisis country-quarters, but these places were not compared.
- **Not every radar.** NISAR (from mid-2026), Japan's and other national radars and
  commercial radar are not counted. Free optical is not counted here (`../blind/` does that
  for the crisis list).
- **Tiny places sit on few squares.** Nauru and Niue are two squares each, Guam four; their
  shares move in big steps. The pass counts say the same thing without the grid.
- **Why** these places were left out of the plan is not shown here; ESA's standing policy
  serves places outside Copernicus priorities "on a best effort basis"
  (`../../../access_ledger/`, row 18a).

## Rerun

```
gapwatch ledger --watchlist gapwatch/data/indo_pacific_watchlist.csv --from-year 2019 --outlines 10m \
    --local gapwatch/local --out gapwatch/local/ip
```

About 40 minutes in three shards (`--shard 1/3` and so on); China, Australia and Indonesia
take longest.
