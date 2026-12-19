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

## The Yale set: "41 burned" checked against Yale's own report (17 December, second pass)

Prompted by the write-up's reading of Yale's news page, which says "at least 28 of 41
communities ... were depopulated following arson attacks ... between 31 March and 12 June
2024". The report itself (Yale HRL with NASA Harvest, March 2026, the PDF linked from that
page and cited in `sudan_radar/data/events_yale_hrl_2024.csv`) was read again:

- Executive summary: RSF "razed at least 41 rural farming communities north and west of
  El-Fasher, Sudan between 31 March to 12 June 2024" [confirmed].
- Same summary: "28 (68 percent) of these communities appear to have no visible pattern
  of life" since the razing [confirmed]. The news page's 28 is this count, not a count of
  villages razed inside the window.
- The report's word is "razed"; its indicators are burned, charred and discoloured
  structures and repeated burning. It gives no per-community dates and does not count
  burn scars per community. Ten were razed more than once.

**Verdict.** "41 burned" overstated the wording, not the dates. Changed to "razed" in
`sudan_radar/README.md`, `sudan_radar/docs/fire_flags.md`, `EDITORIAL.md` (idea K), the
radar post draft, and two reading-list notes. `MANIFESTO.md`, the first draft post and
`sudan_radar/docs/critique.md` already said razed. The write-up's own correction (that up
to 13 of the 41 fell outside the window) does not hold against the report, so it was
corrected in `research/2026-12-17-findings-in-context.md`, and the roadmap no longer plans
an "in-window subset" rescore. The event table's `kind` column keeps the schema value
`burned`; it is a category, not a quoted claim.

**Does the AUC 0.21 need a caveat?** Not for dating. The primary test takes "before"
scenes before 31 March and "after" scenes after 12 June (`search.plan_stacks`), so where
in the window each village was razed cannot move it, and all 41 were razed in the window
by the report's account. Two smaller caveats, now stated in the critique:

- The amendment 5 dry-months step test only looks at dates up to 31 May. A village razed
  between 1 and 12 June has no "after" date in that series. The report gives no
  per-village dates, so how many is unknown [unverified].
- 13 of the 41 show reduced or near-normal life afterwards. Rebuilding or new crops could
  blur the after-scenes at those sites. That would not change the pre-registered result,
  but a split of the 28 against the 13 is a cheap check, added to the roadmap [unverified].

## The June caveat, bounded (17 December, third pass)

The second pass left one caveat unverified: the amendment 5 step test uses radar dates
only up to 31 May, so a village razed between 1 and 12 June has no after-date in it. The
VIIRS fire record already downloaded for `sudan_radar/docs/fire_flags.md` gives each site's
fire-flag dates inside its own window (1 km discs, the same run). Of the 41 North Darfur
sites, 23 had a flag; 22 of them were first flagged by 31 May and fewer than 5 between 1
and 12 June, none after. 18 had no flag. So for at least 22 of 41 a fire came before the
step test's last date [likely: a fire flag is not the razing date, and the 18 unflagged
sites are unknown]. The step test's failure is not explained by June razings among the
flagged sites. Recorded in `sudan_radar/docs/critique.md`. Counts only; per-site dates stay
in the git-ignored `local/` folder.

## Full rerun by land area, 19 December 2026

The crisis ledger (36 countries) and the world ledger (140 countries, six parts) were
rerun from 2019 on the live Planetary Computer archive with the area columns, on
GitHub Actions (runs 50437463372 and 50437461357; read back through the new
`ledger-print` job). [confirmed for this archive]

- **Same data:** every one of the 1,116 crisis and 4,340 world country-quarter square
  shares came out identical to the committed ledgers, and `scripts/global_share.py`
  rebuilds `ledger/world/global.csv` from them byte for byte. Only the pass counts moved,
  in 6 crisis and 349 world rows (for example Argentina 2019 Q2, 277 to 254), with no
  share changing; the archive's scene list has changed since 16 Dec. The committed pass
  counts are kept.
- **By land:** 2022 Q1 26.5% of the world's land dark (35.8 million km², 27 countries at
  least 25%), against 25.5% by square; 24.2% on average over 2022 Q1 to 2025 Q1, against
  23.5%. Russia 64 to 67% by land (60 to 64% by square). Canada crosses 25% in 2022 Q1
  (25.2%, 20.8% by square). NASA's archive moves less: 28.0% to 28.2% in 2022 Q1.
- **Crisis countries:** at most 3 points (Libya 70% to 73%); Sudan's worst quarter 92%
  by land (91% by square). No crisis country-quarter crosses the 25% line, so the seven
  dark spells are unchanged.

The area columns are now in `ledger/ledger.csv` and `ledger/world/ledger.csv`; the world
total by land is `ledger/world/global_by_area.csv`. The published tables by square stay,
with the land figures beside them.

## Code review, 19 December 2026

**"Share of land" counted grid squares, not land.** The ledger's `share_below_minimum` is
the share of 0.25 degree squares below three passes, each square counted alike. Squares
shrink toward the poles, and a border square that holds a sliver of a country counts in
full. `weigh.land_share` then multiplies that square share by each country's true area,
so the world figures carried the square count's bias. The ledger now also writes
`area_share_below_minimum` and `area_share_with_none`, which weigh each square by the
land inside it (`coverage.cell_weights`); `weigh` reads them when present.

Rerun for 2022 on the live Planetary Computer archive for the four countries where it
matters most. The square shares came out identical to the committed ledger, row for
row, so this is the same data. [confirmed for this archive]

| Country | Dark, 2022 Q1-Q4, by square (as published) | By area |
|---|---|---|
| Russia | 60.6%, 63.0%, 62.3%, 63.1% | 65.5%, 66.2%, 65.0%, 66.0% |
| Canada | 20.8%, 18.7%, 14.6%, 15.2% | 25.2%, 22.3%, 17.4%, 18.1% |
| Kazakhstan | 59.6% each quarter | 58.4% to 58.5% |
| Mongolia | 75.7%, 66.9%, 73.5%, 78.9% | 76.4%, 66.9%, 74.1%, 79.9% |

The bias runs the other way from what the review guessed: Russia's and Canada's dark
land lies in their larger, southern squares, and the far north was imaged. Together
these four add about 1.3 million km² of dark land in 2022 Q1 (about 0.9 points of the
world's land), so the world headline of 25.5% (34.4 million km²) is, if anything, low,
not high. Russia reads 65 to 66% by area in 2022, against the published 60 to 64%.
The published figures stand as computed by square until the world ledger is rerun in
both archives with the new columns (the six-part `world` job); the low-latitude crisis
countries, Sudan's 91% included, move by under a point. [likely]

**Searches now reach past the place they judge.** Two searches only listed footprints
that touched the place itself, so a pass whose outline stopped a few km short was
never fetched: the conflict and people count's "outlines 15 km wider" column
(`exposure.py`), and the swath-edge image check (`scripts/edge_image_check.py`, which
searched about 1 km around each city). Both now search the full 15 km
(`hcommon.grid.grown_bounds`). The margin-0 counts, which every headline uses, cannot
change, since a footprint must cover the place to count. Reruns on the live archive:

- The edge image check, 2022 and 2023, same 150 cities: it found 193 and 184 more
  passes stopping 0 to 15 km outside a city, Microsoft's terrain-corrected image had no
  scene reaching the city for any of them, and still no city-quarter changed verdict
  (7.0% and 5.8%). [confirmed for these 150 cities]
- The people count at each city's own position: see `ledger/people/README.md`.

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

## Sudan radar AUC without the three mismatched windows (19 December 2026)

Rerun on real Sentinel-1 RTC scenes from Planetary Computer, footprints from the Yale
report's appendix F kept in `sudan_radar/local/` (git-ignored). Three burned rows
(yhrl24-28, -29, -34) carry their own windows while their placebo controls copy the
standard one; two of the three were scored.

| Check | Result |
|---|---|
| Primary AUC, 2024 against 2021, as scored | 0.204 (published 0.21) [confirmed] |
| Same, without the three pairs | 0.188, 95% 0.09 to 0.30 [confirmed] |
| Same, controls given matching windows | 0.240, 95% 0.14 to 0.35 [confirmed] |
| Against 2020: as scored / without / matched | 0.272 / 0.246 / 0.291 [confirmed] |

The finding stands: burned villages did not score higher than the same ground in earlier
years. Details and the method in `sudan_radar/docs/critique.md`; code
`sudan_radar/scripts/window_check.py`.

