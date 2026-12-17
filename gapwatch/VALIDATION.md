# Validation pass: gapwatch, Sudan radar and the radar post draft (17 December 2026)

What was checked, how, and what changed. Scope: `gapwatch/`, `sudan_radar/`, the findings
they feed in `MANIFESTO.md`, `EDITORIAL.md`, `RETRO.md`, and the unpublished draft
`posts/drafts/02-the-war-europes-free-radar-didnt-see.md`.

## Headline numbers rerun from the real sources

| Claim | How it was rerun | Result |
|---|---|---|
| UCDP GED 26.1 is the file the conflict ledger used | Downloaded `ged261-csv.zip` again from `ucdp.uu.se/downloads` and compared SHA-256 | Byte-identical (zip and CSV) [confirmed] |
| Sudan 2024: 645 events, 589 dark; 6,224 deaths, 5,607 dark | Fresh 2024 events from that download, `gapwatch exposure --at point --areas SDN,TCD`, live Planetary Computer search | Identical, row for row; Chad 2024 identical too [confirmed] |
| World totals per year (`ledger/conflict/totals.csv`) | Summed from `exposure.csv` | All five years match |
| Sudan holds 85% of dark deaths 2022 to 2024; without Sudan under 1% a year | Recomputed from `exposure.csv` | 85.5%; 0.9%, 0.3%, 0.3%, 0.0% [confirmed] |
| 97% of Sudan's 2025 Q4 deaths in El Fasher district | Recomputed from the fresh UCDP file | 60,713 of 62,603 (97%), all of them in October [confirmed] |
| Khartoum: 28 passes in 2021, none in 2023 or 2024 | Live Planetary Computer search over a small box on the city centre | 28 in 2021, all Sentinel-1B; 0 in 2023; 0 in 2024 [confirmed] |
| First free radar image of Khartoum after the war: 18 April 2025 | Same search, March to April 2025 | **Wrong for this archive.** Sentinel-1C imaged the whole box on 6 April 2025, then 18 and 30 April. NASA's copy (ASF), searched on 16 December, listed 18 April as its first; ASF can't be reached from here now, so that is not rechecked. |

## Citations

All 12 outside sources in the draft (ESA's May and November 2022 talks and Sentinel-2
facts page, the Sentinel-1C pages, CEOBS, MERIP, UNOSAT CE20231504SDN, Capella Space,
the Purdue poster abstract, the Copernicus forum thread, arXiv 2506.14730) and the Al
Jazeera source in the conflict ledger exist and were read again on 17 December 2026.
Seven supported their sentences as written. Five needed changes:

- **Capella Space (biggest).** The draft said Capella "imaged Khartoum's airport for its
  customers from April 2023". The case study (28 September 2023) uses archive images
  from before 15 April and change between 20 and 29 May 2023, and names no customers.
  Reworded to what it says; footnote dated and linked.
- **Sentinel-1B.** "Failed and could not be recovered" rested on the May 2022 talk,
  which still allowed for recovery. Now: stopped working in December 2021, mission
  declared over in July 2022 (November 2022 deck, slide 3).
- **ESA's additions outside Europe.** Added "some small targets" and that some of the
  earthquake zones are in Africa, as the May 2022 slide says.
- **Copernicus forum.** One user asked, not "users".
- **November 2022 deck.** Footnote had the wrong event name; now gives its title,
  authors (Miranda, Potin, Martino), the ESA land training course and the address.
- **May 2022 talk.** It lists nine ESA authors and gives nobody's role, so "ESA's
  mission manager" became "an ESA talk led by Pierre Potin".

## Other fixes

- `ledger/conflict/README.md` headline said 91% of Sudan's 2024 deaths were dark; the
  table says 90% (5,607 of 6,224). 91% is the share of events. Headline corrected.
- The 6 April date is now used in the draft, `MANIFESTO.md`, `EDITORIAL.md`,
  `sudan_radar/docs/radar_blind_spot.md`, `RETRO.md` and the conflict ledger, each
  marked as one archive. The draft lost its "three days after the anniversary" line.

## Made-up data

`tools/check_real_data.py`: 0 problems. Every tracked file under `sudan_radar/data/`
names its public source on each row (Yale Humanitarian Research Lab tables, placebo
windows on the same sites). The only random numbers outside tests are seeded
resampling (bootstrap and permutation tests in `common/src/hcommon/stats.py`) and a
seeded sample of which cities to check in `scripts/edge_image_check.py`; neither makes
data.

## Not checked here

- The NASA-archive (ASF) counts, including its 18 April date: that host can't be
  reached from this environment.
- Wad Madani, El Obeid and El Fasher dates after the gap were not searched again.
