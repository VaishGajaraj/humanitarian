# Next directions: auditing what open intelligence can and cannot see

Research note, 16 December 2026.

Every claim is labelled **confirmed** (I read it in the source, or measured it myself from public data today), **likely** (consistent sources, or a novelty claim that rests on my own search), or **unverified**. "New" always means "I did not find it in my search", so novelty is never better than likely.

The repo's thesis so far: the free instruments people rely on have holes, and the holes are measurable. Gapwatch measured one hole (Sentinel-1 after 1B failed). The directions below apply the same move (count the denominator: where and when could this instrument have seen anything at all?) to instruments that matter for geopolitics and defence: flight tracking and GNSS interference maps, commercial and free imagery under access rules, thermal fire detection, ship tracking, and radar interference.

## Ranked table

| Rank | Direction | Defence / geopolitical relevance | Fit to owner's background | Novelty (my search) | Data reachable from this machine today | Harm risk | First deliverable |
|---|---|---|---|---|---|---|---|
| 1 | **Where open flight tracking is blind:** a coverage ledger for crowdsourced ADS-B, and the denominator under public GNSS-jamming maps | High (electronic warfare, spoofing, civil aviation safety) | High (tracking, track quality, RF anomaly detection) | likely new as a measured per-country, per-quarter ledger | **No.** Every ADS-B host tested returned proxy 403; adsb.lol's README is readable via raw.githubusercontent.com but its release files need GitHub repo access | Moderate, manageable with aggregation rules | One day per quarter, 2023 Q2 to 2026 Q4, gridded share of each country's airspace with any open ADS-B position and with degraded NACp |
| 2 | **Who switched off the lights:** a sourced ledger of imagery access restrictions (law, contract, company choice, failure), each paired with a measured free-archive counterfactual | High (Kyl-Bingaman, Ukraine GEGD suspension, Gaza and Iran-war withholds) | Medium (policy plus measurement; less ML) | likely new as a unified, versioned ledger with measured counterfactuals | **Yes** for free archives (Planetary Computer STAC) and the Federal Register PDF (S3); company and press pages read through the web tool | Low with country-level aggregates | Done in miniature today (Iran, March to April 2026, below); extend to Gaza 2023, Ukraine March 2025, Israel under Kyl-Bingaman |
| 3 | **How often did the fire satellites see the fire?** Detection and clear-view rates of VIIRS/MODIS active-fire products against independently confirmed village burnings | Medium (thermal detection is a classic ISR question) and high humanitarian | High (detection rates, ROC, pre-registration) | likely new as a per-event detection rate against confirmed razings | **Partly.** NOAA VIIRS active-fire granules (from Feb 2024) and night-band data (from May 2023) on AWS: yes. Planetary Computer MODIS fire catalogue: yes, but its data host is blocked. NASA FIRMS: blocked | Low with aggregates (village footprints stay private, as now) | Share of the 41 Yale-confirmed North Darfur razings (31 Mar to 12 Jun 2024) with a VIIRS fire flag nearby, and how many overpasses were clear vs cloudy |
| 4 | **Dark ships or deaf satellites?** AIS reception coverage versus where "dark vessel" claims are made | High (sanctions, shadow fleet, illegal fishing) | Medium (track gaps, pattern-of-life on vessels) | likely narrow: GFW already models reception, but its model stops at 2020 | **No.** Global Fishing Watch, NOAA MarineCadastre, Danish Maritime Authority, AISHub, MarineTraffic all proxy 403 | Low to moderate | Compare published AIS-gap events against a fresh reception estimate, once a source is reachable |
| 5 | **Where free radar is jammed:** Sentinel-1 radio-frequency-interference prevalence as an instrument-quality audit | High | High (RF anomaly detection) | likely new as a country-level prevalence ledger | **No.** RFI annotation sits in GRD product files on a blocked host; the reachable RTC product carries no annotation | **High:** RFI streaks locate military radars (FAS showed Patriot sites); only country aggregates would be safe | Not recommended now |
| 6 | **What open data saw, joined to conflict events** (UCDP/ACLED exposure) | Medium | Medium | Continuation of `gapwatch exposure` (PR #46), not a new direction | **No.** UCDP and ACLED hosts proxy 403 (as the repo already found) | Low | Unchanged: needs ucdp.uu.se allowed |

Night lights (VIIRS day/night band) are folded into direction 3 as an extension rather than ranked alone: power-outage mapping in wars is well covered (NASA Black Marble's Ukraine work), so the new part would again be the denominator (usable clear, dark nights per city per month), which uses the same NOAA AWS bucket.

## 1. Where open flight tracking is blind (top pick, needs one network change)

**Question.** For each country and quarter since 2023, what share of its airspace did the open, crowdsourced ADS-B networks actually hear, at what altitudes; and therefore where can public GNSS-jamming and spoofing maps say "no interference" only because nobody was listening?

**Why it matters.** Public jamming maps are now quoted in news and policy (gpsjam.org, Flightradar24's map). Their silence is read as absence. The Stanford spoofing survey states the problem directly: Russia has little ADS-B data "so many events are likely undetected", and where few aircraft fly "the lack of reports may reflect missing data rather than no spoofing" (confirmed, Lo et al., ION ITM 2026). Nobody I found has measured that denominator country by country. This is the gapwatch method moved from radar to RF.

**Prior art (confirmed unless noted).**
- gpsjam.org: daily map from ADS-B Exchange and airplanes.live; colours hexes by share of aircraft reporting low navigation accuracy; formula `100*(bad-1)/(good+bad)`; hexes with no aircraft or no receivers are left uncoloured; no data before 14 Feb 2022; FAQ does not say the data is downloadable.
- Flightradar24 GPS jamming map: uses NIC; computed "only where there are enough flights and enough Flightradar24 terrestrial ADS-B receivers"; does not say how uncomputed areas are shown or whether data can be downloaded.
- Figuet, Waltert, Felux, Olive (2022), OpenSky data, Black Sea region Feb to Aug 2022: about 7% of 428,644 flights affected; notes large parts of the area have "limited or no ADS-B coverage".
- Schäfer et al., "Jammer on the Horizon" (ION GNSS+ 2023): 1,901 jamming events in Europe from a proprietary network; notes regions of Eastern Europe and the far north are absent; radio horizon about 500 km.
- Lo et al., Stanford (ION ITM 2026): global spoofing 2024 to 2025 (Russia, Myanmar, India-Pakistan border, Middle East), using OpenSky, ADSBExchange, AirNav, airplanes.live; explicitly flags coverage gaps (quoted above).
- OpenSky Report 2025 (arXiv 2505.06254): over 7,000 registered receivers; coverage gaps over oceans, the global South and Africa described from a 500-trajectory map, with no quantitative coverage metric.
- Rahman, Ellerbroek, Hoekstra (Journal of Open Aviation Science): reception-probability model from 23 European OpenSky receivers; no global map.
- adsb.exposed (ClickHouse): interactive visualisation of adsb.lol plus ADS-B Exchange samples; does not measure coverage by region.

**What would be new (likely).** (a) A per-country, per-quarter coverage ledger for open ADS-B, by altitude band, from 2023, with the same "spell" logic as gapwatch. (b) The jamming-map denominator: for each country-quarter, share of airspace where an interference event could have been detected at all, and how that compares with the uncoloured areas on public maps. (c) The self-blinding effect: whether heavy jamming itself removes aircraft positions from open data (aircraft that lose GNSS stop reporting usable positions), so coverage falls exactly where interference is strongest. Kaliningrad, where Lo et al. describe aircraft first losing position then being spoofed, is the natural test.

**Data and reachability.** adsb.lol publishes the whole sky daily under ODbL 1.0, as GitHub releases split into parts, with a small `heatmap/` folder per day (confirmed from adsb.lol's docs; heatmap file size not stated, unverified). The 2025 repository is 2,115 GiB (confirmed from its README, read via raw.githubusercontent.com, HTTP 200). From this machine: api.adsb.lol, opendata.adsb.fi, api.airplanes.live, globe.adsbexchange.com, opensky-network.org, gpsjam.org, flightradar24.com all returned proxy 403; github.com release pages returned 403 because GitHub access to that repository is not enabled for this session. **Needs Vaish:** allow either api.adsb.lol (live snapshots only) or GitHub read access to the `adsblol/globe_history_*` repositories plus their release-asset host, or an OpenSky account (his own, not one I create).

**Fit.** Track quality fields (NIC, NACp, SIL), track gaps and anomaly detection are the same skills as his tracking and RF-anomaly work. An autoencoder over per-cell NACp distributions is a natural, honest ML component, validated against events Lo et al. and Figuet et al. already published.

**Harm and safety.** Moderate. Rules: grid cells and country totals only; never publish individual aircraft tracks, especially state or military aircraft; never publish receiver (feeder) locations; no jammer or spoofer localisation in active war zones (that is targeting information, and the localisation method is already published for the Baltic by the people responsible for it). A coverage map could in principle tell someone where hobbyist receivers do not hear them; real military operators do not depend on that, and the map already exists implicitly in every public tracker, so aggregated publication adds little.

**First deliverable.** For one fixed day per quarter, 2023 Q2 to 2026 Q4 (15 days), from adsb.lol `heatmap/` files: per country, share of H3 resolution-4 cells with at least one ADS-B position above FL100, and share of those cells where more than 10% of aircraft reported NACp below 7 (gpsjam-style). Output `adsb_ledger.csv` and a README listing the five largest blind airspaces. Cross-check three countries against gpsjam's map for the same days by eye before claiming agreement.

## 2. Who switched off the lights: an imagery access ledger with free counterfactuals (start today)

**Question.** When governments or companies restricted commercial imagery of a place, by law, contract or choice, what did the free archives still see over the same place and period?

**Documented restrictions read today.**

| Restriction | Who | When | What | Source and label |
|---|---|---|---|---|
| Kyl-Bingaman limit on US-licensed imagery of Israel | US Commerce (licence condition under Public Law 104-201 s.1064) | Federal Register notice 2020-15770, July 2020 | Limit changed from 2.0 m to 0.4 m GSD, because imagery was "readily and consistently available from non-U.S. commercial sources at a resolution of 0.4 meters" | confirmed (Federal Register PDF read; space.commerce.gov gives 21 July 2020) |
| Gaza imagery restricted | Planet; Maxar released to news outlets on delay; Airbus shared none | From late Oct 2023 | Planet: no access to its 50 cm Gaza imagery since 22 Oct per subscribers; no low or medium resolution of northern Gaza 30 Oct to 1 Nov | likely (Semafor, citing subscribers; Planet said protocols are "not in any way specific to this region") |
| Gaza delay | Planet | Oct 2023 to Oct 2025 ceasefire | 30-day delay with extensive coverage | likely (Al-Monitor, March 2026) |
| Ukraine accounts suspended in GEGD | US government via Maxar's GEGD contract | 7 March 2025; restored by 12 March 2025 report | Only the government-paid GEGD contract; other Maxar contracts unaffected | likely (Euromaidan Press quoting Maxar; Ukrainska Pravda citing Militarnyi and GEGD users) |
| Middle East delay, Iran war | Planet | 96-hour delay, then 14 days from 10 March 2026 (war began 28 Feb 2026) | Iran, nearby allied bases, Gulf states, existing conflict zones | likely (Al-Monitor) |
| Middle East indefinite withhold | Planet, at a US government request to all providers to "voluntarily implement an indefinite withhold" | Email of 4 April 2026 (CJR, 11 May 2026), retroactive to 8 or 9 March 2026 | "Managed access", case by case; no news channel this time | likely (Bloomberg graphic; the fetch summary printed 2025 for the start date, which conflicts with the war's 2026 start, so the year is my correction) |
| Vantor (formerly Maxar) "enhanced access controls" | Vantor | March 2026 | Says it decides independently; long avoids distributing images of US or allied bases | likely (Al-Monitor) |
| Copernicus priority after Sentinel-1B | ESA | November 2022 | Sentinel-1A plan adjusted "giving priority to Copernicus Services and Participating States" | confirmed in the repo already (gapwatch world README); the ledger already measured its effect |

**First real counterfactual (measured today, confirmed for this archive and box).** Microsoft Planetary Computer STAC, bounding box 44 to 63.5 E, 25 to 39.8 N (covers Iran plus slices of its neighbours and the Gulf), item counts:

| Collection | Mar to Apr 2025 | Mar to Apr 2026 (Planet delayed, then withheld) |
|---|---|---|
| Sentinel-1 RTC | 1,176 items, images on 61 of 61 days | 1,439 items, 61 of 61 days |
| Sentinel-2 L2A | 10,014 items, 61 of 61 days | 10,117 items, 61 of 61 days |

So while the main commercial daily-revisit provider withheld this region, Europe's free optical and radar archives kept imaging it every day, and radar imaged it more often than a year earlier (likely because Sentinel-1C began delivering data in spring 2025, as the repo already records). Caveats: item counts, not area coverage; one archive; the box is not Iran's outline. Rerun on 16 December 2026 for 1 March to 30 April inclusive (61 days); the figures above are from that rerun, which replaced a first run over a 60-day window. Script: `access_ledger/scripts/stac_count.py`; output: `access_ledger/results/middle_east_box_mar_apr_2025_2026.jsonl`.

**Prior art.** Bloomberg's 2026 graphic charted Planet's restricted area from Planet's API metadata, once, for one company (confirmed it exists; method only noted as "Planet Labs API"). Al-Shabaka's memo and EAMENA's reform work cover Kyl-Bingaman (search results, not read). FAS (Korda) noted Google Earth's blurring of Israel under the same law. **New (likely):** one versioned, sourced ledger across law, contract, voluntary company policy and instrument failure, with a measured free-archive counterfactual for every entry, labelled by evidence strength.

**Reachability.** Planetary Computer STAC: 200. Federal Register PDF via s3.amazonaws.com: 200. federalregister.gov, ecfr.gov, govinfo.gov, nesdis.noaa.gov, planet.com, maxar.com, dataspace.copernicus.eu: proxy 403 (press and agency pages were read through the web tool instead).

**Fit.** Geopolitics and ISR policy; less ML. It gives the repo its spine: instruments go dark by failure (Sentinel-1B), by policy (Kyl-Bingaman), by contract (GEGD), and by company choice (Planet, Vantor).

**Harm.** Low if counts stay at country or box level. Do not publish lists of individual free scenes over named military bases during a live war.

**First deliverable.** `access_ledger/restrictions.csv` (one row per restriction, with dates, actor, legal basis, primary or secondary source URL, label) and `access_ledger/counterfactual.csv` (free Sentinel-1 and Sentinel-2 counts per affected country and window vs the same window a year earlier). Gaza Oct to Dec 2023 and Ukraine 7 to 12 Mar 2025 are the next two rows.

## 3. How often did the fire satellites see the fire?

**Question.** Of village burnings that others have already confirmed, what share did free active-fire products flag, and on how many overpasses could the sensor see the ground at all?

**Why it matters.** Investigators lean on NASA FIRMS to date and corroborate burnings. CIR's Sudan Witness methodology lists FIRMS as one of three monitored sources, says "weather conditions can prevent fire detection", reports a FIRMS false positive (waste burn pits at Haskanita) and a confirmed burning with no FIRMS heat anomaly (Sekali), but gives no miss rate (confirmed). Ren et al. (Los Alamos and Descartes Labs, about 2020) found anomalous fire counts in Rakhine in 2017 but did not compute per-village detection (confirmed). George Mason's 2025 arXiv paper says MODIS and VIIRS are unreliable for small fires and uses PlanetScope instead (confirmed).

**New (likely).** A pre-registered per-event detection rate and clear-view rate for VIIRS 375 m active fire against an independent confirmed set, reported with the same honesty as the Sentinel-1 null result already in the repo.

**Data and reachability (confirmed today).** NOAA's VIIRS Enterprise active-fire granules for S-NPP sit in the public AWS bucket `noaa-nesdis-snpp-pds` (HTTP 200), with monthly folders from February 2024, so the 31 Mar to 12 Jun 2024 window is covered. I downloaded one granule (934,753 bytes, 20 Apr 2024); its `fire_mask` legend has classes for not processed, bowtie, glint, water, clouds, clear land and four fire confidences, so "looked and clear" can be counted per overpass. Geolocation needs the matching `VIIRS-IMG-GEO-TC` files from the same bucket (size unverified). NOAA-20 is in `noaa-nesdis-n20-pds`. Planetary Computer's MODIS 14A1 catalogue answers (daily fire mask from 2000), but its data host `modiseuwest.blob.core.windows.net` returned proxy 403. FIRMS itself returned 403. The day/night band (`VIIRS-DNB-SDR`) is there from May 2023 for a night-lights extension.

**Fit.** High: a detection-rate study with pre-registration, ROC and confusion matrices; reuses `sudan_radar` safeguards and the private footprints.

**Harm.** Low: village footprints stay in git-ignored folders; publish only aggregate rates.

**First deliverable.** For the 41 Yale-confirmed razings: number of S-NPP overpasses in the window with clear land, cloud and fire within about 750 m of each footprint; aggregate share with any fire flag; same for controls. Pre-register the radius and confidence threshold first.

## 4. Dark ships or deaf satellites?

**Prior art (confirmed).** Paolo et al., *Nature* 2024: 72 to 76% of industrial fishing vessels and 21 to 30% of transport and energy vessel activity missing from public tracking; the paper says coastal areas with poor satellite reception create blind spots and that many untracked transport vessels were in poor-reception areas. Global Fishing Watch's gap documentation: an AIS disabling event needs reception above 10 positions per day, using a monthly modelled reception layer for 2017 to 2020 that "has not been updated past 2020"; the page does not say whether the layer is public.

**New (likely, narrow).** A current reception estimate and a check of which published "going dark" claims sit in areas of poor reception. Crowded field (GFW, SkyTruth and commercial maritime analytics firms; unverified beyond GFW).

**Reachability.** None: globalfishingwatch.org, its API gateway, NOAA MarineCadastre, Danish Maritime Authority, AISHub and MarineTraffic all proxy 403. GFW's API also needs an account token, which only Vaish could create.

**Harm.** Low to moderate (sanctions evasion is the obvious misuse of a reception map, but GFW already publishes the concept).

## 5. Where free radar is jammed (not recommended now)

**Prior art (confirmed).** FAS (Matt Korda, on Harel Dan's discovery) used Sentinel-1 interference "X" patterns to identify likely Patriot battery sites in Israel and the Gulf. ESA's RFI technical note: RFI detection and mitigation arrived in processor version 3.40, with per-product XML in `annotation/rfi/`; no regional statistics. Janes and Hackaday have covered the OSINT use (search results, not read).

**Why not now.** Any map finer than a country turns into an air-defence emitter map during live wars. The only safe product is a country-quarter prevalence of RFI-flagged scenes, as an instrument-quality warning to users. Data host for GRD annotations (`sentinel1euwest.blob.core.windows.net`) returned proxy 403; the reachable RTC product has no RFI annotation.

## 6. Conflict-event exposure (continuation)

Already built as `gapwatch exposure`. UCDP (`ucdp.uu.se`, `ucdpapi.pcr.uu.se`) and ACLED (`acleddata.com`, `api.acleddata.com`) still return proxy 403; ACLED also needs an account. HDX (`data.humdata.org`) and GDELT also 403. Keep as a dependency of directions 1 to 3, not a direction.

## Recommendation

**Top pick: direction 1, where open flight tracking is blind**, with direction 2 built in parallel because it can start today.

Reasons:
1. It carries the repo's one proven idea (measure the denominator before trusting the signal) into the domain the owner wants: electronic warfare and GNSS interference, a live defence and civil-aviation safety issue across the Baltic, Black Sea, Middle East, Myanmar and the India-Pakistan border.
2. The gap is named by the field's own best paper (Lo et al. 2026) and is not filled by gpsjam, Flightradar24 or OpenSky's report, none of which publishes a coverage measure (confirmed for what I read).
3. It is the closest match to the owner's background: track quality, gaps, anomaly detection over RF-derived fields.
4. The safety rules are simple and checkable: grids and countries, no aircraft, no feeders, no emitter localisation.
5. Its one blocker is a single network decision by Vaish (GitHub read access to adsb.lol's history repositories, or api.adsb.lol, or his own OpenSky account), not missing data.

Direction 2 should start now because it is fully reachable, already has a real first result, and gives the repo's public framing a clear spine: free and commercial eyes go dark by failure, policy, contract and choice, and the ledger measures what remained. Direction 3 is the best purely humanitarian follow-on and is also reachable today.

What I would not do: direction 5 beyond country aggregates, and any per-aircraft or per-vessel tracking of identifiable state assets.

## Sources

Read in full or in part today (web tool or curl):

- https://www.bloomberg.com/graphics/2026-satellite-imagery-restrictions-iran/
- https://www.al-monitor.com/originals/2026/03/us-satellite-firm-extends-middle-east-image-delay
- https://www.semafor.com/article/11/05/2023/satellite-companies-are-restricting-gaza-images
- https://euromaidanpress.com/2025/03/08/maxar-confirms-us-government-blocked-ukrainian-access-to-satellite-data/
- https://www.pravda.com.ua/eng/news/2025/03/12/7502459
- https://www.space.commerce.gov/?p=3951
- https://s3.amazonaws.com/public-inspection.federalregister.gov/2020-15770.pdf (Federal Register notice 2020-15770, read locally)
- https://fas.org/publication/an-x-reveals-a-diamond-locating-israeli-patriot-batteries-using-radar-interference/
- https://sentinel.esa.int/documents/247904/0/DI-MPC-OTH-0540-1-1-RFI-Tech-Note/1e327218-18f3-c1f9-cbab-5d3af11ac793
- https://gpsjam.org/faq
- https://www.flightradar24.com/blog/inside-flightradar24/gps-jamming-map/
- https://arxiv.org/html/2505.06254v1 (OpenSky Report 2025)
- https://journals.open.tudelft.nl/joas/article/download/7895/6437?inline=1 (Rahman, Ellerbroek, Hoekstra)
- https://digitalcollection.zhaw.ch/bitstream/11475/26900/3/2022_Figuet-etal_GNSS-jamming-air-traffic-Eastern-Europe_engproc.pdf
- https://disco.cs.rptu.de/downloads/publicationfiles/jammer_on_the_horizon.pdf
- https://web.stanford.edu/group/scpnt/gpslab/pubs/papers/Lo_ION_ITM_2026_Observations_of_Spoofing.pdf
- https://clickhouse.com/blog/interactive-visualization-analytics-adsb-flight-data-with-clickhouse
- https://www.adsb.lol/docs/open-data/historical/
- https://raw.githubusercontent.com/adsblol/globe_history_2025/main/README.md
- https://www.nature.com/articles/s41586-023-06825-8 (Paolo et al. 2024)
- https://globalfishingwatch.github.io/GFW_technical_documentation/files/gaps.html
- https://arxiv.org/pdf/2512.07925v1 (Atwal, Pfoser, Rothbart, George Mason)
- https://arxiv.org/pdf/2003.08874 (Ren et al., Rohingya detectability)
- https://www.info-res.org/_files/ugd/186c16_a52e61646b374537ae16f45d05121cc6.pdf (CIR Sudan Witness fire methodology)
- https://sudanwitness.info-res.org/pages/fires-methodology (page rendered only metadata; nothing used)
- https://science.nasa.gov/earth/earth-observatory/tracking-night-lights-in-ukraine-150002/
- https://planetarycomputer.microsoft.com/api/stac/v1/collections and /search (STAC metadata: modis-14A1-061, sentinel-1-grd, sentinel-1-rtc, sentinel-2-l2a)
- https://noaa-nesdis-snpp-pds.s3.amazonaws.com/ and https://noaa-nesdis-n20-pds.s3.amazonaws.com/ (bucket listings; one VIIRS EFIRE granule, 20 Apr 2024)
- Repo files: README.md, ROADMAP.md, gapwatch/ledger/world/README.md, gapwatch/README.md (for the ESA priority quote and the exposure tool)

Seen in search results only, not read (no claim rests on them): al-shabaka.org memo on Kyl-Bingaman; eamena.org/node/1298636; janes.com piece on SAR interference for OSINT; hackaday.com 2022 radar piece; PMC7284985 (RFI detection in Sentinel-1 SLC); citizenevidence.org 2021 VIIRS guide (redirect loop); Felux et al. 2023 ION ITM; Liu et al. 2022 ION ITM.

## Reachability log

All times UTC, 16 December 2026, from this machine through its egress proxy. "proxy 403" means the session's network settings do not allow the host (curl: CONNECT tunnel failed, response 403). The proxy asked not to probe hosts beyond need, so testing stopped once each direction's main sources were covered.

| Time | URL | Result |
|---|---|---|
| 19:53:15 | https://opensky-network.org/api/states/all?lamin=45.8&lomin=5.9&lamax=47.8&lomax=10.5 | proxy 403 (host not allowed) 0.185093s |
| 19:53:15 | https://opensky-network.org/ | proxy 403 (host not allowed) 0.015908s |
| 19:53:16 | https://s3.opensky-network.org/data-samples/ | proxy 403 (host not allowed) 0.011651s |
| 19:53:16 | https://api.adsb.lol/v2/point/52.3/4.76/25 | proxy 403 (host not allowed) 0.259652s |
| 19:53:17 | https://api.adsb.lol/ | proxy 403 (host not allowed) 0.261156s |
| 19:53:17 | https://opendata.adsb.fi/api/v2/lat/52.3/lon/4.76/dist/25 | proxy 403 (host not allowed) 0.258157s |
| 19:53:18 | https://api.airplanes.live/v2/point/52.3/4.76/25 | proxy 403 (host not allowed) 0.264921s |
| 19:53:18 | https://globe.adsbexchange.com/ | proxy 403 (host not allowed) 0.270313s |
| 19:53:19 | https://samples.adsbexchange.com/ | proxy 403 (host not allowed) 0.258395s |
| 19:53:20 | https://gpsjam.org/ | proxy 403 (host not allowed) 0.259388s |
| 19:53:20 | https://gateway.api.globalfishingwatch.org/v3/ | proxy 403 (host not allowed) 0.258438s |
| 19:53:21 | https://globalfishingwatch.org/ | proxy 403 (host not allowed) 0.259824s |
| 19:53:21 | https://firms.modaps.eosdis.nasa.gov/api/ | proxy 403 (host not allowed) 0.258756s |
| 19:53:22 | https://firms.modaps.eosdis.nasa.gov/data/active_fire/modis-c6.1/csv/MODIS_C6_1_Global_24h.csv | proxy 403 (host not allowed) 0.260476s |
| 19:53:22 | https://eogdata.mines.edu/ | proxy 403 (host not allowed) 0.257906s |
| 19:53:23 | https://ladsweb.modaps.eosdis.nasa.gov/ | proxy 403 (host not allowed) 0.260528s |
| 19:53:24 | https://blackmarble.gsfc.nasa.gov/ | proxy 403 (host not allowed) 0.259729s |
| 19:53:24 | https://ucdp.uu.se/ | proxy 403 (host not allowed) 0.269363s |
| 19:53:25 | https://ucdpapi.pcr.uu.se/api/gedevents/24.1?pagesize=1 | proxy 403 (host not allowed) 0.258931s |
| 19:53:25 | https://acleddata.com/ | proxy 403 (host not allowed) 0.259062s |
| 19:53:26 | https://api.acleddata.com/ | proxy 403 (host not allowed) 0.259235s |
| 19:53:27 | https://data.humdata.org/ | proxy 403 (host not allowed) 0.263648s |
| 19:53:27 | https://www.gdeltproject.org/ | proxy 403 (host not allowed) 0.269679s |
| 19:53:28 | https://api.gdeltproject.org/api/v2/doc/doc?query=jamming&mode=artlist&maxrecords=1&format=json | proxy 403 (host not allowed) 0.259522s |
| 19:53:28 | https://planetarycomputer.microsoft.com/api/stac/v1 | 200 0.368715s |
| 19:53:29 | https://cmr.earthdata.nasa.gov/search/collections.json?keyword=VIIRS&page_size=1 | proxy 403 (host not allowed) 0.258742s |
| 19:53:29 | https://www.ecfr.gov/api/versioner/v1/titles.json | proxy 403 (host not allowed) 0.263885s |
| 19:53:30 | https://www.federalregister.gov/api/v1/documents.json?per_page=1 | proxy 403 (host not allowed) 0.260886s |
| 19:53:31 | https://www.govinfo.gov/ | proxy 403 (host not allowed) 0.261680s |
| 19:53:31 | https://www.law.cornell.edu/ | proxy 403 (host not allowed) 0.265988s |
| 19:53:32 | https://www.nesdis.noaa.gov/ | proxy 403 (host not allowed) 0.259878s |
| 19:53:32 | https://www.planet.com/ | proxy 403 (host not allowed) 0.258774s |
| 19:53:33 | https://www.maxar.com/ | proxy 403 (host not allowed) 0.261671s |
| 19:53:34 | https://sentinels.copernicus.eu/ | proxy 403 (host not allowed) 0.260116s |
| 19:53:34 | https://dataspace.copernicus.eu/ | proxy 403 (host not allowed) 0.260704s |
| 19:53:35 | https://catalogue.dataspace.copernicus.eu/odata/v1/Products?$top=1 | proxy 403 (host not allowed) 0.258413s |
| 19:53:35 | https://www.navcen.uscg.gov/ | proxy 403 (host not allowed) 0.258524s |
| 19:53:36 | https://www.faa.gov/ | proxy 403 (host not allowed) 0.259526s |
| 19:53:36 | https://www.easa.europa.eu/ | proxy 403 (host not allowed) 0.258663s |
| 19:53:37 | https://api.github.com/repos/wiedehopf/readsb | 403 0.044320s |
| 19:53:37 | https://raw.githubusercontent.com/ | 301 0.381102s |
| 19:53:38 | https://registry.opendata.aws/ | proxy 403 (host not allowed) 0.006840s |
| 19:53:38 | https://www.marinetraffic.com/ | proxy 403 (host not allowed) 0.010557s |
| 19:53:39 | https://www.aishub.net/ | proxy 403 (host not allowed) 0.258514s |
| 19:53:39 | https://web.ais.dk/aisdata/ | proxy 403 (host not allowed) 0.258817s |
| 19:53:40 | https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2024/index.html | proxy 403 (host not allowed) 0.258343s |
| 19:53:40 | https://hub.marinecadastre.gov/ | proxy 403 (host not allowed) 0.258778s |
| 19:53:41 | https://www.flightradar24.com/ | proxy 403 (host not allowed) 0.258635s |
| 19:53:42 | https://www.earthdata.nasa.gov/ | proxy 403 (host not allowed) 0.260603s |
| 19:53:42 | https://export.arxiv.org/api/query?search_query=all:ADS-B&max_results=1 | proxy 403 (host not allowed) 0.259084s |
| 19:53:43 | https://www.icao.int/ | proxy 403 (host not allowed) 0.262032s |
| 19:53:43 | https://www.notams.faa.gov/ | proxy 403 (host not allowed) 0.257125s |
| 19:53:44 | https://ourairports.com/ | proxy 403 (host not allowed) 0.259028s |
| 19:53:44 | https://davidmegginson.github.io/ourairports-data/airports.csv | proxy 403 (host not allowed) 0.258800s |
| 19:53:56 | https://planetarycomputer.microsoft.com/api/stac/v1/collections | 200 1.106703s 1759322B |
| 19:53:57 | https://github.com/ | 400 0.174855s 138B |
| 19:53:58 | https://noaa-jpss.s3.amazonaws.com/?list-type=2&max-keys=5&delimiter=/ | 200 0.171438s 648B |
| 19:53:58 | https://dataforgood-fb-data.s3.amazonaws.com/?list-type=2&max-keys=3 | 200 0.413697s 1286B |
| 19:55:41 | https://github.com/adsblol/globe_history_2025/releases | 403 0.092320s 736B |
| 19:55:41 | https://raw.githubusercontent.com/adsblol/globe_history_2025/main/README.md | 200 0.499672s 2661B |
| 19:55:41 | https://source.coop/root-geospatial/flight-tracks | proxy 403 (host not allowed) 0.008460s 0B |
| 19:55:41 | https://data.source.coop/ | proxy 403 (host not allowed) 0.009206s 0B |
| 19:56:21 fr2020-15770 200 177137B |  |  |
| 19:55:48 | https://planetarycomputer.microsoft.com/api/stac/v1/search (modis-14A1-061, Darfur box, Apr 2024) | 200, 5 items returned |
| 19:56:21 | https://s3.amazonaws.com/public-inspection.federalregister.gov/2020-15770.pdf | 200, 177,137 B |
| 19:56:52 | https://planetarycomputer.microsoft.com/api/stac/v1/search (sentinel-1-grd) | 200; item assets list no RFI annotation |
| 19:56:59 | https://sentinel1euwest.blob.core.windows.net/... (GRD product annotation, signed) | proxy 403 |
| 19:57:04 | https://modiseuwest.blob.core.windows.net/... (MODIS 14A1 FireMask, signed, 64 KB range) | proxy 403 |
| 19:57:11 | https://noaa-nesdis-snpp-pds.s3.amazonaws.com/VIIRS_EFIRE_VIIRSI_EDR/2024/04/20/EFIRE-VIIRSI_v1r2_npp_s202404200000551_...nc | 200, 934,753 B |
| 19:59:03 to 19:59:55 | https://planetarycomputer.microsoft.com/api/stac/v1/search (4 paged counts, Iran box) | 200 throughout |

Note on github.com: plain curl returned 400, and release pages returned 403 with the message that GitHub access to that repository is not enabled for this session; raw.githubusercontent.com served the README (200).
