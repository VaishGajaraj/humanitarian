# Roadmap

Kept current as the work moves. Last revised 16 December 2026 (after the retrospective, `RETRO.md`).

## Goal

Open, reproducible software and findings that help people who document harm to
civilians, such as Khthon, Yale's Humanitarian Research Lab and the Centre for
Information Resilience, decide which free satellite data they can rely on, and for
what. The particular angle here is testing: does a free data source actually show
what people assume it shows, measured against harm that others have already
confirmed, with the code public and failures reported as plainly as successes.

## Frame (16 December 2026)

The repository's purpose and standard of evidence are now stated in `MANIFESTO.md`:
count what the open instruments could have seen, and find out who decided when they
went dark. Ranked next directions, with prior art and a reachability log:
`research/2026-12-16-next-directions.md`.

- **Access ledger (started).** `access_ledger/`: 29 documented restrictions, delays
  and reprioritisations of Earth observation, sourced and labelled. First measured
  counterfactual done (Iran and the Gulf, March to April 2026). Gaza from 22 October
  2023 and Ukraine 7 to 12 March 2025 done the same way (16 Dec): the free archives'
  coverage did not move in either. Next: the same check for Planet's own catalogue,
  which needs an account.
- **Open flight-tracking coverage (started).** `adsb_ledger/`: per-country,
  per-quarter share of flown land that adsb.lol's open archive hears well enough to judge
  GPS interference, 35 sample days 2024 to 2026 (findings K to M). Tied to the radar
  ledger on 17 Dec (finding N): Sudan, Chad, Libya and South Sudan were dark to both in
  every quarter of 2024 to early 2025, Colombia in early 2024. Reviewed the same day and
  the NIC counts fixed (README, "Changes after review"). The ledger join now lives in the
  shared package as `hcommon.compare`, for any two country-quarter ledgers. The self-blinding test (finding O, 17 Dec) was
  pre-registered and not supported: the typical square is heard as fully on jammed days,
  but a quarter lose 5 points or more, mostly inside EASA's regions, and the worst days
  could not enter the test. Next: a pre-registered test of the low-NIC hints outside
  EASA's regions against published notices. The version where each day is judged from
  the eight neighbouring squares, so a square's quiet days can enter (finding P, 17 Dec),
  was pre-registered and not supported either (median 0, p 0.94). Safety: countries only in public; no aircraft tracks,
  no receiver locations, no emitter localisation.
- **Did the fire satellites see the fire? (done, 17 Dec).** Pre-registered
  (`sudan_radar/docs/preregistration_fire.md`), then run on NOAA's VIIRS fire product:
  56 to 57% of the 55 confirmed burned villages had a flag within 1 km, against 10 to
  12% of discs 5 km away and of the same places a year later; the misses were seen clear
  hundreds of times, so cloud does not explain them (`sudan_radar/docs/fire_flags.md`).
  The sites were partly found with VIIRS, and Yale's own per-village checks match these
  flags exactly (16 of 55 had no thermal detection in either), so the rate is an upper
  bound. CIR's Sudan Witness fire map also uses NASA fire data, and no imagery-only list
  with positions was found (17 Dec), so the open lists share this tilt [likely]. A survey
  of Yale's reports (fire_flags.md) found every listed village in the November 2024
  Kutum report had a VIIRS date, and only four 2026 sites found without fire data. The tool
  now prints the independence table when given the source's own fire check
  (`--source-thermal`). Next: the same test on NASA's own product if a reachable copy
  exists.

- **Photo geolocation (started 16 Dec).** `geolocate/`: clue search over open Overture
  Maps data, tested on 527 pieces of footage Bellingcat and CIR geolocated in Ukraine.
  17 Dec: names (signs, streets) and clues read from captions; with the captions' own
  clues, 6% of events end within 10 sites (31% in the best case). `OpenMap` is the
  reusable part for other projects (label event points with what is around them).
  17 Dec, third test: an open image model (CLIP) read clue kinds from 110 street
  photos with known GPS; 4.5% ended within 10 sites of a 12 km box, against 24.5% for
  a perfect reader and 0% for guessing. Railways, water and factories read well; signed
  places never. Validation rerun the same day: both earlier tests reproduce exactly.
  Next: read signs in the photo (text recognition), sun and shadow checks.

- **Plan reader (started 17 Dec).** `gapwatch/ledger/plans/`: ESA's published
  acquisition plans read per country; matched the archive in 50 countries in November
  2026. Next: rerun weekly as plans are published, and keep a dated record so a future
  gap shows up before it happens.

## Rules that apply to everything below

- No precise location of a person, village, camp or facility in this repository.
  Footprints and per-site results live in git-ignored `local/` folders.
- Every claim is labelled confirmed, likely or unverified.
- Publish aggregates and methods, never new detections or maps that could guide an
  attack or expose people.
- Research only: no contact with people on the ground, armed groups or officials.

## Now: can free radar see a burned village in rural Sudan?

`sudan_radar/`. Tests Sentinel-1 (C-band, free) and NISAR (L-band, free for passes
from 17 June 2026, released from 20 July) against 41 North Darfur communities that Yale's Humanitarian Research Lab
confirmed razed between 31 March and 12 June 2024, plus control villages.

| Step | State |
|---|---|
| Novelty check | done: optical documentation is extensive; radar on rural Sudan was not found |
| Change detection, scoring, safeguards, CI | merged |
| Pre-registration of hypotheses and thresholds | merged, amendments 1 to 3 added 16 Dec |
| Simulated end-to-end run and first critique | merged (`sudan_radar/docs/critique.md`) |
| NISAR readers | moved to the Understory repo (PR #8, merged); this study will call them from there |
| Footprints and controls | done: 200 m discs kept private; controls are the same sites in 2021 and 2020 |
| Coverage probe | partly done: Planetary Computer covers the 2024 sites on track 138 in every year tested |
| First real scores (Sentinel-1, March to June 2024 razings) | done 16 Dec: no detection (AUC 0.21, nothing above threshold); see the critique |
| Dry-season event table | tried on Kutum, October 2024: no Sentinel-1 coverage there in 2022 to 2024 |
| Coverage gap, 2022 to 2024 | found and recorded; a coverage check now comes before any new test |
| Dry-season test on 2025 or later events | blocked: Yale's 2025 North Darfur reports give no locations |
| Dry-months step test on the first table (amendment 5) | done 16 Dec: fails (VV AUC 0.46 and 0.38); exploratory hint that VH darkens, now pre-registered as amendment 6 |
| Radar blind spot, 2022 to 2025 | written up in `sudan_radar/docs/radar_blind_spot.md`, checked against two archives; `scripts/archive_gap.py` reruns it |
| Retrospective of all claims (`RETRO.md`) | done 16 Dec: zero counts hold in both archives; cause sharpened (central Sudan was 1B-only); two draft claims corrected; VH hint is about 0.3 dB relative to its ring and came out of a forking-paths search |
| Check whether the event and control series share a track | done 16 Dec: all on track 138, so viewing geometry matches |
| Bootstrap intervals on the VH hint | done 16 Dec: AUC 0.75 (0.61 to 0.86) and 0.78 (0.65 to 0.89); still exploratory |
| Coherence | needs an Earthdata login (NISAR) or a reachable Sentinel-1 SLC archive |
| First NISAR run (events after June 2026) | blocked on an Earthdata login and on whether NISAR acquires over Sudan |
| Fire flags, VIIRS and MODIS, on the 55 villages of 2024 | done 17 Dec: VIIRS 31 of 55, MODIS 5 of 55 (`docs/fire_flags.md`) |
| MODIS on the 2003-04 Darfur burnings | blocked: the US State Department's list of villages confirmed damaged or destroyed, 2003 to 2010, is a CSV on the Humanitarian Data Exchange (data.humdata.org), which this machine can't reach. Whether that list leaned on fire data is unverified; check its notes first |

**Blocks only Vaish can lift:** a NASA Earthdata login, and either running the
search and download steps on his own machine or allowing this cloud machine to reach
a radar archive (for example Microsoft's Planetary Computer, which serves
Sentinel-1 terrain-corrected backscatter without an account).

## Next avenues, ranked

Each was checked against published work on 16 December 2026. "New" means I found no
published work doing it; that is a claim about my search, so it is labelled likely.

### 1. Were the fields planted? Radar for rain-fed farming under cloud

- **Question.** In Darfur and Kordofan's rain-fed belt, how much farmland was planted
  in each rainy season since 2023, compared with before the war?
- **Why it matters.** Planting is decided in June and July, months before a harvest
  fails. A drop in planted area is an early famine signal, and Sudan has confirmed
  famine (IPC Phase 5) in parts of North Darfur and South Kordofan per FEWS NET.
- **What exists (confirmed).** Optical NDVI studies of farmland loss: World Vision's
  *The Hollowed Earth* (July 2026, about 40,000 km² degraded), Al Jazeera's Sentinel-2
  analysis of the Gezira, Rahad and Suki schemes (May 2026), and IFPRI's Greater
  Khartoum working paper (2025). They centre on irrigated schemes in the east and
  centre. FAO published a remote-sensing estimate of summer cultivated area whose
  sensors I could not read.
- **What is new, narrowed (likely).** FAO already estimates cultivated area for the
  whole country each summer (down 14.6% in 2023, above baseline in 2024), with
  sensors its summary page does not name. No radar estimate for Darfur or Kordofan
  was found. So the new part is a pre-registered check of whether radar agrees with
  those estimates in conflict areas, where cloud and grass greening are hardest on
  optical methods, and dating planting from the coherence drop that ploughing
  causes. Details: `research/2026-12-16-planted-area-novelty.md`.
- **Sharpest form.** NISAR's own published cropland algorithm (variation of VH
  backscatter over a season) is weakest in semi-arid grassland, where Sudan's
  rain-fed belt lies. Test it there, then test whether adding coherence (lost when a
  field is ploughed) fixes the grassland false positives.
- **Before building.** Read FAO's full report (its site is blocked from this
  machine) and reuse published Sentinel-1 cropland work from the Sahel.
- **Data.** Sentinel-1 since 2017 (a pre-war baseline), NISAR from mid-2026, crop
  masks from public products.
- **Who it helps.** Famine early warning (FEWS NET, WFP, FAO), aid planners, and
  journalists checking claims about harvests.
- **Safety.** Field-level maps show where people live and farm. Publish only
  aggregates by locality and season.
- **Reuses.** The change detection, coherence, safeguards and pre-registration
  pattern from `sudan_radar/`.
- **Status (16 December 2026).** First real test done (`planted_area/results/h2/`).
  On Sentinel-1 over the five Darfur states, 2019 to 2021, NISAR's season-variation
  signal matched the direction of FAO's harvest change in 7 of 10 state-years, the
  registered pass mark, but a rule that knows only the year gets 9 of 10, and unsown
  land in the same squares moved the same way in all 10. Correcting for unsown land
  leaves differences the size of the noise. So this signal measures Darfur's season,
  not its sowing. Also found: FAO's 2019 and 2020 mission reports disagree on Darfur's
  2019/20 area by up to a third. The sowing coherence dip (for Kordofan's tractor-farmed
  schemes) is still untested and needs complex radar pairs. Next, if this avenue
  continues: a signal a hand-sown field has and grass lacks, for example late-season
  canopy height or a structure change at harvest, tested first in Kordofan where FAO
  splits farming systems. Critique: `planted_area/docs/critique.md` (entries 5 to 8).

### 2. Where can free radar see at all? A coverage audit (first version done)

- **Status (16 December 2026).** Done for Sudan with Sentinel-1:
  `sudan_radar/docs/radar_blind_spot.md`. Neighbours and other conflicts
  counted the same day: Mali, Burkina Faso, Niger, Tigray and eastern Congo kept
  coverage. Corrected later the same day by the world ledger
  (`gapwatch/ledger/world/`): the gap was not Sudan's alone; about 20 countries and a
  quarter of the world's land outside Antarctica went dark from 2022 to early 2025. Next: NISAR once its catalogue is reachable.


- **Question.** For each Sudanese state and month since 2023, how many Sentinel-1 and
  NISAR scenes exist, from how many tracks, and how long are the gaps?
- **Why it matters.** Sentinel-1B failed in December 2021, which left central Sudan with almost
  no images until Sentinel-1C began delivering data in spring 2025, and NISAR's coverage of Sudan is not yet confirmed. Investigators need
  to know where radar is even an option before they try it.
- **Why it may be new (likely).** Coverage maps exist per mission, but I found none
  framed around conflict zones and the windows investigators care about.
- **Data.** ASF search results only; no downloads. `scripts/coverage_probe.py` already
  does most of it.
- **Safety.** State-level counts carry no risk.

### 2b. A public coverage ledger, and the monitor that writes it (first version merged)

Inspired by how WireScreen and The Wire China pair a dataset with a publication
(`research/2026-12-16-wirescreen-teardown.md`).

- **What.** `gapwatch/`: for every country rated High or Very High in the INFORM
  Severity Index, count how much of it free radar (Sentinel-1) and cloud-free optical
  (Sentinel-2) saw in the last 90 days, against the same weeks in earlier years. Flag
  areas that went dark, rank them by severity, say what can still be used, and record
  provenance for every number. Runs on a schedule and keeps a monthly public ledger.
- **Why.** It would have shown Sudan's radar blind spot in 2022, a year before the
  war. Nobody publishes this (likely).
- **Publication loop.** Each month, one chart from the ledger (the equivalent of The
  Wire China's "Big Picture" page) and, when the ledger shows something, a Field Test
  post built on it. First chart built (16 Dec): `gapwatch chart` draws the share of land
  without free radar by quarter from `global.csv` as a static SVG, no map
  (`gapwatch/ledger/world/chart.svg`).
- **Users.** Open-source investigators and newsrooms planning stories, humanitarian
  mapping teams deciding where to request commercial tasking, ESA and Copernicus as an
  outside check, researchers separating absence from blindness.
- **Backtest (16 Dec).** Run as if on 30 June 2023, it flags Sudan (83% of the
  country below one radar look a month), Chad (47%) and South Sudan (31%), and not
  Mali. It also showed free optical imagery kept seeing Sudan, which corrected the
  draft post. See `gapwatch/docs/critique.md`.
- **Critique.** It shows where satellites did not look, not what happened there. One
  catalogue (Planetary Computer) is a single point of failure; add ASF for radar. A
  full run of 36 countries takes about two hours. Sentinel-1's plans are published in
  advance, so a forecast of the next gap from those plans could beat counting after
  the fact; worth checking next.
- **Not taken from WireScreen.** Sales to defence or intelligence buyers, per-person
  dossiers, and paywalled data.

First full run (16 Dec 2026): no radar gaps anywhere now; three cloud-only flags.
The 2024 baselines showed southern Libya was dark too, which no flag raised. Next
for 2b: a `ledger` mode that walks back through past windows and lists every
country and year that went dark, and flagged countries sorting above quiet ones.
Ledger built and published in `gapwatch/ledger/` (16 Dec 2026): Sudan, Chad, Libya
and South Sudan dark from 2022 Q1 to 2025 Q1, Colombia's east to mid-2024. Next: run
it on every country, not just the crisis list, and add ASF as a second archive.
Done the same day: every country but Antarctica (`gapwatch/ledger/world/`, nearly a
quarter of the world's land dark 2022 Q1 to 2025 Q1, Russia a third of it; every
Copernicus country at 0%), and ASF as a second archive in the quarterly job.
Next for 2b, in order:
1. Done: the 36-country two-archive comparison agrees in 1,115 of 1,116 quarters.
2. Run the ASF ledger on the world list in GitHub's runners, in parallel jobs (one
   job per batch of countries), so the global share is in two archives. Built:
   the workflow's `world` job runs `data/world_watchlist.csv` in six jobs and
   compares the archives; first run started 16 Dec.
3. An equal-area grid, so the global share does not lean on country areas. Checked
   instead with true cell areas for three big northern countries: shares move by 3
   points at most (critique entry 20). Not worth a schema change.
4. The same ledger for Sentinel-2's cloud-free optical, to answer whether the
   optical record filled the radar hole in the same places. Done as `gapwatch
   blind` (`gapwatch/ledger/blind/`): it filled the deserts, not the cloudy north
   of South America or Angola's rainy season.

### 2c. Forecast the next gap from ESA's published plans (on hold: prior art)

- **What.** ESA publishes Sentinel-1 acquisition plans as KML files, each covering
  about the next 20 days, per satellite (now Sentinel-1C and 1D; Sentinel-1A's plans
  end on 30 June 2026). Each data take has its mode, times, orbit and footprint.
  Overlaying them on the watchlist would show a coming gap *before* it opens, instead
  of counting it afterwards.
- **Why it may matter.** Sudan's gap was visible in ESA's plans from January 2022 on,
  if anyone had looked at them against a list of crises (likely; the plans archive I
  could see starts in 2025, and yearly zips are said to exist).
- **Practical.** The plans host is not reachable from this cloud machine, and the
  work does not route around a blocked host through GitHub's runners; it waits until
  the host is allowed here. The field
  names inside each data take need checking against a real file before the parser is
  trusted.
- **Safety.** Plans are public and global; output stays country level.
- **Prior art (16 Dec 2026), checked before building.** Two open tools already read
  ESA's plans per place: `swathcast` (egagli on GitHub; Sentinel-1, Sentinel-2,
  Landsat and NISAR plans, with a live map) and `overpass-planner` (simon-donike;
  compares predicted passes with ESA's plans). Rebuilding a per-place forecast would
  copy them. What neither does, as far as their READMEs say, is run a list of crises
  and say which ones are about to go dark. If that is ever wanted, the cheaper route
  is a thin wrapper that reads one of them, not a new parser. Until then the ledger
  (2b) is the better use of time.
- **Practitioners already noticed the gaps, without naming places.** A February 2026
  thread on the Copernicus Data Space forum, "Missing Sentinel-1 IW Monthly Mosaic
  coverage (2022–2025)", asked why mosaics had holes. Replies put it down to the
  Sentinel-1B failure and to plans that put Europe first and the rest on a best-effort
  basis; none named which countries were affected (read directly on 16 December
  2026; the "Europe first" words are a forum user's, not ESA's). The ledger answers that question for
  the crisis list.
- **Was the gap planned? (parked, 16 Dec 2026).** A narrower, backward-looking test:
  overlay ESA's archived plans for 2022 to 2024 on the dark countries and ask whether
  the dark quarters were planned that way or were planned and then not delivered. That
  would turn "likely cause: Sentinel-1B failure plus Europe first" into a confirmed or
  refuted claim. The archive page (read through a page reader on 16 Dec 2026) lists
  Sentinel-1A plans only from January 2025, and says yearly zips exist for Sentinel-1B
  and 1C without saying which years (unverified whether 2022 to 2024 Sentinel-1A plans
  are kept at all). The host, sentinels.copernicus.eu, is blocked here; parked until
  it is allowed.
- **The one-satellite map, before and after (done, 17 Dec 2026).** Without the plans,
  the archive answers part of it: in early 2016, when Sentinel-1A last flew alone, 22%
  of Sudan got no image in a quarter; in 2023, 82% (fewer than three: 89% and 83%).
  Between the two the regular plan was widened to India, DR
  Congo, Somalia, Mali, Niger and Mauritania but not Sudan, Angola or Libya
  (`gapwatch/ledger/world/one_satellite.csv`). Next: the same in NASA's copy, and the
  archived plans if the host is allowed, to date each addition.

### 2d. How much of the fighting happened in the dark? (first run done, 17 Dec 2026)

- **Question.** Of the conflict events recorded from 2022 to early 2025, and of the
  deaths in them, what share happened in a place and quarter that free radar did not
  look at? Counting land says how big the hole was; counting events says how much it
  mattered.
- **Built (16 Dec 2026).** `gapwatch exposure`: reads a local file of dated, located
  events, puts each on the ledger's grid and checks the radar looks its own cell got
  in its own quarter. Writes counts per country and year only. Events with a vague
  location (UCDP `where_prec` above 3, ACLED `geo_precision` above 2) are counted and
  left out. The events file must sit in `local/`.
- **Data.** UCDP's Georeferenced Event Dataset 26.1 (free, no account), now reachable.
  ACLED needs an account and its terms limit redistribution, so it comes second.
- **Result (17 Dec 2026, `gapwatch/ledger/conflict/`).** 1 to 3% of events and 1 to 7%
  of deaths, 2021 to 2025, fell where free radar was dark, against 23.5% of land. Sudan
  holds 85% of the dark deaths of 2022 to 2024 (90% of its own 2024 deaths dark).
  Without Sudan the dark share of deaths is under 1% every year.
- **Checked.** Argentina 2022 (132 events, all dark) is one gang's violence in Rosario,
  a city the image itself shows was off the swath in 2022.
- **Split by kind (17 Dec 2026).** Sudan 2024: 92% of deaths in fighting and 87% in
  attacks on civilians dark; its 2023 and 2025 attacks on civilians mostly seen.
- **Split by quarter (17 Dec 2026, `sudan_by_quarter.csv`).** Every Sudan quarter from
  2024 Q1 to 2025 Q1 had 84 to 97% of its recorded deaths dark; 2025 Q2 51% (coverage
  back mid-quarter); 2025 Q3 and Q4 none, including the North Darfur deaths of 2025 Q4.
- **Exact places only (17 Dec 2026).** Keeping only events UCDP places at the spot
  itself, Sudan 2024 Q1 to 2025 Q1 stay 89 to 98% dark; 2023 quarters rise (Q2 6% to
  17%), so vague placement pulled the early shares down, not up.
- **2026 so far (17 Dec 2026, `candidate_2026/`).** UCDP's monthly candidate events,
  January to September 2026: 5 of 13,644 events and 10 of 50,738 deaths dark, all in
  Chad in Q1; Sudan none. Rerun on each monthly file and on UCDP's 2027 release.
- **Finer outlines (17 Dec 2026, `finer_outlines/`).** The 8,029 events the coarse 110m
  country map dropped were recounted with the 10m outlines (`--outlines 10m`): 7,680
  placed, 3 dark. World dark share of deaths falls slightly (2024 6.8% to 5.7%); Sudan
  unchanged. Use `--outlines 10m` for the 2027 rerun.
- **Next.** Repeat in the NASA archive (ASF) once that host is reachable from here.
- **Weakness to keep in mind.** A cell is 0.25 degrees; an event placed at a district's
  centre can sit in the wrong cell. The share is a share of recorded events, and
  recording itself may have dropped where nobody could see; that bias runs toward
  undercounting the dark.
- **Safety.** No event, place or coordinate leaves `local/`; country-year counts only.

### 2e. People in the dark (first run done)

- **What.** The same exposure count, with cities in place of events: Natural Earth's
  populated places weighted by population, one row per city per quarter
  (`gapwatch/ledger/people/`). In 2022 and 2023 about 6 to 7% of listed city-dwellers
  (140 to 160 million in an average quarter, judged at each city's position) lived where
  free radar was dark, against
  0.2% in 2021; Rio de Janeiro, Pyongyang, Luanda and Harare had no passes in 2023.
- **Next.** The NASA archive (`people` job in the workflow), then a gridded population
  layer for rural people, if one becomes reachable. Earthquakes (USGS) would test the
  same tool on disasters; that host is blocked here too.

### 2f. Earthquake country (first run done)

- **What.** The same exposure count on the GEM Global Active Faults map, weighted by
  kilometres of fault (`gapwatch/ledger/faults/`). Faults were dark 7 to 8% in 2022 and
  2023, against about a quarter of land, but no less often than cities: the ledger
  cannot separate a seismic priority from a population priority.
- **Done.** The NASA archive agrees (7.5% and 7.2%), run with the workflow's `faults`
  job and `exposure --part`.

### 2g. Does NISAR fill the gap? (done, 16 December 2026)

- **Question.** NISAR, NASA and ISRO's L-band radar, is free for passes from 17 June
  2026. Does it look at the places Sentinel-1 left dark, Sudan first?
- **How.** `gapwatch ledger --archive asf-nisar` counts NISAR GCOV products at ASF per
  country per quarter, the same way as Sentinel-1; the workflow's `nisar` job runs it
  for the crisis list in 2026, beside Sentinel-1 in the same archive. Search only: no
  login, nothing downloaded.
- **Why it matters.** L-band sees through more vegetation and decorrelates less, so if
  it reaches Darfur it is the next test for the village study; if it does not, that is
  a second gap worth reporting.
- **Result.** July to September 2026: every one of the 36 crisis countries had at most
  0.2% of its land below three NISAR looks (Sudan 143 passes). So NISAR reaches Darfur.
  `gapwatch/ledger/nisar/`. Next: the village test in L-band, which needs Vaish's free
  NASA Earthdata login to download images.

### 2h. Same mode in both archives (done, 16 December 2026)

- `--source sentinel-1-iw` counts land-mode scenes only in Planetary Computer. With it,
  the two archives agree within half a point over 139 countries (28.7% and 28.3% dark
  in the gap quarters). Left open: the French Southern and Antarctic Lands and four
  countries that still differ (critique 34).

### 2j. Swath edges: outline or image? (settled 17 Dec for Microsoft's outlines)

- **Question.** How much do the ledgers move if a square near a swath's edge is judged
  by the image instead of the archive's outline?
- **Why it matters.** The two archives draw a scene's edge up to about 15 km apart, and
  the image itself showed each archive wrong at different cities (critique 39). Every
  ledger here counts outlines.
- **Plan.** Rerun the people count with outlines grown and shrunk by 15 km to give a
  range; then, for squares inside that band, read the image at the square's centre in
  Microsoft's terrain-corrected copy. Report the range first, the image check second.
- **Safety.** Country-level and city-level counts only, as now.
- **Water at square centres (16 Dec 2026).** The city count now judges each city at its
  own position (critique 42). The settlement-map count still judges each 0.25 degree
  square at its centre, which can fall on water. Fix: `population_cells.py
  --weighted` writes each square's population-weighted centre, counted with `--at
  point`. Done 17 Dec: 186M and 150M dark (2022, 2023) against 189M and 150M by
  centre, no country moving more than 3 points; the floor is now 228M to 265M.
- **Image check at 150 sampled cities (17 Dec 2026).** `scripts/edge_image_check.py`:
  the image had data at the city on all 1,123 edge passes inside Microsoft's outlines, and
  no city-quarter changed verdict in 2022 or 2023; the city count (6 to 7%) stands, and
  the 17% narrow bound is ruled out for these outlines
  (`gapwatch/ledger/people/edge_image_check.csv`).
- **Image checks so far (16 Dec 2026).** Five towns near a swath edge read at the
  square's centre: NASA's outline was right at Valencia and Maracay, Microsoft's at
  Córdoba, Rosario and Gogrial (South Sudan). No pattern by archive yet.

### 3. A claims ledger: confirmed, likely, unverified

- **Question.** For each reported attack on a settlement, which sources report it,
  what evidence each rests on, and what label it earns.
- **Why it matters.** It makes this work auditable, gives the radar study cleaner
  ground truth, and lets a reader see why something is called confirmed.
- **What exists (confirmed).** Verification toolkits and standards (for example the
  Berkeley Protocol and OSINT verification checklists), and monitors' own databases.
- **Why build it anyway.** Not for novelty. It is a small, open schema and checker
  that the other avenues depend on.
- **Safety.** Locality-level only; no coordinates; sources linked, not copied.
- **First piece, for my own writing (16 December 2026).** `posts/check_claims.py` fails
  CI when a draft states a figure without a label, uses a label other than confirmed,
  likely or unverified, labels something confirmed without a footnote, or cites a
  footnote it never defines. Its first run found five unlabelled or wrongly labelled
  figures in the two drafts, all fixed. The ledger for other people's claims comes
  after it.
- **Second piece (16 December 2026).** `check_claims.py --findings` holds the ledgers'
  and results' READMEs and the editorial plan to the same rule for their bold findings,
  in CI.

### 4. Climate and extremism: is the rainfall record broken where armed groups rule? (first run done, 17 Dec 2026)

- **Question.** After an armed group takes hold of an area, do the two open satellite
  rainfall records that climate-conflict studies use (NOAA's PERSIANN-CDR and
  CMORPH-CDR) disagree more, and does the open rain-gauge record (GHCN-Daily) thin out?
  A measurement question; it does not test whether climate causes extremism, which the
  literature disputes (`climate_extremism/research/literature.md`).
- **First run (17 Dec 2026).** Pre-registered before counting
  (`climate_extremism/PREREGISTRATION.md`); five treated and control pairs, 1998 to
  2025, every day of both records. All three tests failed: the records did not drift
  apart (mean change in disagreement +0.000, 95% interval -0.073 to +0.078, against a
  level of about 0.7), and gauge days fell in only three of five pairs. Exploratory:
  open gauge days in central and northern Mali and the Euphrates and Tigris area fell
  close to zero after the onset years (`climate_extremism/results/tests.md`).
- **Part 2 (17 Dec 2026, after he allowed the UCDP and CHIRPS hosts).** Pre-registered
  separately (`climate_extremism/PREREGISTRATION_events.md`). UCDP events were not located
  or sourced worse in dry seasons (both tests failed). H5 passed as pre-registered (the
  record changed the answer in all five areas), but with season-years resampled too
  (unplanned check, Dec 17 validation) only the Euphrates and Tigris area keeps a clear
  link, found by PERSIANN and CHIRPS and not CMORPH; the other four show no clear link in
  any record (`climate_extremism/results/events/tests.md`).
- **Next, in order.**
  0. Question 5 robustness is done: cells and years resampled together (validation
     pass), then a spatial block bootstrap, lags and event counts (Amendment 1, Dec 17,
     pre-registered; the Euphrates link held, `hcommon.stats.two_way_bootstrap` now takes
     `blocks`). Placebo checks (Amendment 2, pre-registered) downgraded the Euphrates
     link to unverified: next season's rain shows the same link. Amendment 3
     (pre-registered, per-cell trends, three seasons of rain together) retired it: no
     area keeps a link (`hcommon.stats.panel_bootstrap`). Next: add GDELT (now
     reachable) to compare a curated and an automated event record, pre-registered first.
  1. A check both records cannot share: compare each with NOAA's vegetation record
     (NDVI, reachable open bucket) season by season, before and after onset, so a loss
     both records share would show.
  2. Where open gauges stopped: a per-country ledger of GHCN-Daily rain-gauge days per
     year since 1990, worldwide, using `hcommon` (it is a coverage ledger, like
     gapwatch's, for a different instrument).
  3. Done in part 2 (event half); hosts allowed 17 Dec 2026.
  4. Lake Chad's open-water extent from open optical and radar records, against the
     "shrinking lake" story.
- **Shared parts.** `common/` (`hcommon`) now holds what gapwatch and this project share.
  Still to move, one project at a time with tests before and after: gapwatch's
  catalogue transports, adsb_ledger's grid and quarter code, sudan_radar's downloaders.

## Considered and dropped

- **Displacement camp growth.** Already documented closely with optical imagery by
  Yale HRL and news organisations, including Tawila and Dar As Salaam. Camps are
  large and visible, so radar adds little. Dropped.
- **Damage to water points, hospitals and markets.** Single wells and buildings are
  below free radar's resolution, and hospital damage in Khartoum is already counted
  by Yale HRL. A live map of working water points or clinics could guide an attack.
  Dropped.

## How the work runs

Each piece goes through the same loop: build it, critique it honestly (is it
correct, is it safe, would an investigator use it), write the critique into the repo,
fix what can be fixed, then pick the next item. Critiques live beside the code, for
example `sudan_radar/docs/critique.md`.
