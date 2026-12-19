# Free radar over the sea: the Western Pacific and the South China Sea (19 December 2026)

The land ledgers count how much of each country Europe's free Sentinel-1 radar looked at
each quarter. At sea the same count says where open radar could find ships at all: Global
Fishing Watch, the main open source of radar vessel detections, finds vessels in Sentinel-1
scenes and publishes the footprint of each scene it searched, so a sea square the satellite
skipped is a square where no open radar detection was possible. This ledger counts, for
seventeen sea zones and every quarter from 2019 Q1 to 2026 Q3, the share of 0.25 degree sea
squares with fewer than three Sentinel-1 passes over their centre.

Built with `gapwatch/scripts/sea_ledger.py` from the zones in `../../data/sea_zones.csv`
(coarse whole-degree boxes with land cut out by Natural Earth's 10m outlines; study areas,
not legal boundaries). One archive: Microsoft Planetary Computer's `sentinel-1-grd`
collection, read on 19 December 2026. Counts per zone and quarter only.

## What it shows

**Much of the South China Sea is outside free radar's regular view, and has been since
before the 2022 satellite loss.** About half of its sea squares had fewer than three passes
in a quarter in every period: 53% on average in 2019 to 2021, 52% in 2022 to 2024 and 50% from
2025 Q3 to 2026 Q3. Around the Spratly Islands it was 79% in each of those periods, and around
the Paracels 98% to 100%. [confirmed for this archive]

**The North Sea, the control, was never dark in any quarter.** [confirmed for this archive]

**When Sentinel-1B failed, the waters around the Solomon Islands lost the most, from 54% to
99%; around Guam, already 73%, it reached 90%.** [confirmed for this archive] Counting the five zones added later, the Korea
Strait (4% to 41%), the Sea of Japan (19% to 52%) and the East China Sea (46% to 66%) rose more
than Guam's waters. (Corrected 19 December 2026: this line said Guam and the Solomon Islands
lost the most.)

| Zone | 2019 to 2021 | 2022 to 2024 | 2025 Q3 to 2026 Q3 |
|---|---|---|---|
| Solomon Islands waters | 54% | 99% | 53% |
| Guam and Northern Marianas waters | 73% | 90% | 64% |
| East China Sea | 46% | 66% | 37% |
| Sea of Japan | 19% | 52% | 20% |
| Yellow Sea | 21% | 27% | 11% |
| Taiwan Strait | 25% | 25% | 21% |
| Palau waters | 100% | 84% | 20% |
| Luzon Strait | 52% | 28% | 19% |

Each cell is the average share of sea squares below three passes a quarter. [confirmed for this archive]

**Five more zones (added 19 December 2026, same run settings).** The Strait of Malacca and
the Sulu and Celebes Seas were never dark (0% in every period). The Andaman Sea held at
about 30% throughout (32%, 32%, 28%). The Korea Strait went from 4% to 41% in 2022 to 2024
and back to 6%. The water east of Taiwan was the darkest of the five: 61%, 70% and 36%.
[confirmed for this archive]

## What it does not show

- **Not where ships were.** It counts where the satellite looked, nothing about vessels.
- **Not every free radar.** Sentinel-1 also takes small open-ocean "wave mode" vignettes,
  which are not in this collection; NISAR (from mid-2026)
  and commercial radar are not counted. Japan's own radar satellites are not counted either.
- **One archive.** NASA's copy (ASF) cannot be reached from the machine this ran on; the
  two archives agreed in 1,115 of 1,116 crisis country-quarters on land (`../README.md`), but
  sea zones have not been compared. Labels say "for this archive" for that reason.
- **Zone boxes are coarse.** A zone is a box of whole degrees, so the shares depend on where
  the box is drawn; open-ocean corners of a box pull its share up. The North Sea control is
  drawn the same way.
- **The `passes` column counts scenes that touch the zone's sea** (since the 19 December
  rerun; before, every scene the box search returned). A scene can touch the sea without
  covering any square's centre, so the Paracel zone shows a few passes in quarters where
  every square had none; read `share_below_minimum` and `share_with_none` for coverage.
  The rerun left every share unchanged.

## Who else does this

Global Fishing Watch publishes the scene footprints behind its detections
(globalfishingwatch.org, May 2024 data release). We found no published per-zone, per-quarter
count of where those footprints are missing [likely]. CSIS's Asia Maritime Transparency
Initiative documents the outposts themselves with commercial imagery, a different question.

## Rerun

```
python gapwatch/scripts/sea_ledger.py --zones gapwatch/data/sea_zones.csv --from-year 2019 \
    --local gapwatch/local --out gapwatch/local/sea
```

About 30 minutes for the seventeen zones. Add a zone by adding a row to the CSV.
