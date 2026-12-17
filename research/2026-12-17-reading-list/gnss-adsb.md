# GNSS interference monitoring from open data, and open flight-tracking coverage

Emitter
locations that some papers publish are deliberately not repeated here.

## Reading list

### ADS-B methods: low NIC, position jumps, spoofing signatures (new since the repo's list)
- **Felux, Lenders, Strohmeier, Figuet, Monstein (2025). Navigating Turbulence: Understanding New GNSS Risks in Conflict Zones.** CyCon 2025, NATO CCDCOE Publications. https://www.lenders.ch/publications/conferences/cycon25_2.pdf (opened 2026-12-17; full text). Repository record: https://orbilu.uni.lu/handle/10993/66929 (opened; abstract page)
  - Found: OpenSky ADS-B, Jan-Dec 2024. Jamming = hourly ratio of low-NIC (<4) to high-NIC (>6) flights; spoofing = position jumps, impossible speeds, incoherent altitudes, kept only when several aircraft agree. "Daily detections peaked at 1,500 flights", falling to ~500 by late 2024. Hotspots: Black Sea, Eastern Mediterranean, India-Pakistan border, Kaliningrad, North Korea's southern border. Of 397 transatlantic flights spoofed over the Black Sea in summer 2024, 10% still broadcast severely reduced performance entering oceanic airspace. Coverage section (as read): OpenSky >7,000 receivers, 400-500 km line of sight, saturated in Europe/US, "many African countries" uncovered; the method cannot see interference where there is no coverage or traffic.
  - Bears on us: confirms (adsb_ledger method) and opens a gap: they state the blindness qualitatively; they do not measure it. Our 7-15% vs 84-93% judgeable-land figure is a quantified version of their caveat.
  - Label: confirmed

- **Park, Lee, Son (2026). Track-Consistency-Based GNSS RFI Monitoring Using Crowdsourced ADS-B Sensor Networks.** arXiv:2607.09700 (v2 Aug 2026; listed as IEEE Sensors Letters). https://arxiv.org/abs/2607.09700 (opened 2026-12-17; abstract)
  - Found: 605 million 1090 MHz reports over Northeast Asia, Dec 2025-Feb 2026; three-stage position-jump screen, track-consistency check (to remove receiver-timestamp artefacts), multi-aircraft grouping. 166 event clusters inside a NOTAM window, none before it; over 99% of confirmed anomalies still carried high ADS-B quality indicators.
  - Bears on us: contradicts-in-part / method to reuse: our low-NIC ranking would miss almost all of these spoofing-type anomalies. Our "judgeable" denominator is a jamming denominator, not a spoofing one.
  - Label: confirmed (abstract)

- **FrontierSI PNT Labs with Aireon data (April 2026). GNSS Spoofing Detection in Aviation using ADS-B Data (white paper).** https://aireon.com/wp-content/uploads/2026/04/White-Paper-GNSS-Spoofing-Detection-in-Aviation-1.0-1-1.pdf (opened 2026-12-17; full text)
  - Found: space-based ADS-B (Iridium NEXT). Detectors: an independent position check against multilateration (>3 NM), a derived integrity category, NIC/NACp drops, duplicate ICAO addresses, "FTC0" position-less messages, track breaks, impossible kinematics. Cases in Peru, Australia, and a Myanmar-region event that put an aircraft's reported position thousands of miles off. Notes NIC/NACp can stay nominal during spoofing. "GNSS spoofing is no longer a phenomenon confined to conflict zones or politically sensitive regions."
  - Bears on us: method to reuse (FTC0 and track-break signatures bear directly on finding O); context for Myanmar.
  - Label: confirmed (vendor white paper, not peer-reviewed)

- **Garcia, Sirigu, Dolan (April 2025). Observations of trends in GPS anomalies affecting aviation (Aireon white paper).** https://aireon.com/wp-content/uploads/2025/05/Aireon-White-Paper-GPS-Anomaly-Trends.pdf (opened 2026-12-17; full text)
  - Found: space-based ADS-B, Aug 2024-Jan 2025, H3 resolution-3 hexes normalised by reports and movements. Anomaly types: low integrity, duplicate addresses, FTC0 (unknown position), track discontinuities, improbable tracks. Dec 2024 duplicate-address clusters near Lahore and Yangon. As read, FTC0 gaps "could also come from unintentional 1090 MHz interference", and ADS-B only samples where aircraft fly.
  - Bears on us: method to reuse for finding O: under jamming an aircraft can keep transmitting without a position (FTC0), so "hidden" vs "position-less" must be separated. Also confirms the traffic-sampling denominator problem.
  - Label: confirmed (vendor white paper)

- **Pleninger, Hospodka, Steiner, Lukeš, Topková, Pilmannová, Kraus (2025). Aircraft resilience to GNSS jamming and impact on ADS-B quality indicators.** The Aeronautical Journal 129(1336):1629-1646. https://www.cambridge.org/core/journals/aeronautical-journal/article/abs/aircraft-resilience-to-gnss-jamming-and-impact-on-adsb-quality-indicators/1E108079665E240F684FDA562D44FF85 (opened 2026-12-17; abstract)
  - Found: controlled jamming of several aircraft types (Airbus, Boeing, King Air, Tecnam); tracked NIC, NACp, SIL, SDA across jamming power, including when "quality indicators drop to zero"; estimated power needed to break tracking and to prevent reacquisition.
  - Bears on us: method to reuse: ground truth for how NIC behaves by aircraft type; supports treating NIC=0 as a jamming symptom, and suggests fleet mix can bias low-NIC shares between regions (a confound for our Europe vs crisis-country comparison).
  - Label: confirmed (abstract)

- **Eichstaedt, Budroweit, Stehle (2026). Detecting and Measuring Global GNSS Signal Interference via Space-Based ADS-B Surveillance.** IEEE SHaRC 2026 (DLR). https://elib.dlr.de/226012/ (opened 2026-12-17; abstract)
  - Found: uses the space-based ADS-B archive of ESA's PROBA-V; derives ADS-B detection approaches; "Some initial results show the feasibility of the listed approaches".
  - Bears on us: opens a gap: a non-commercial space-based ADS-B archive could cover regions our ground-receiver archive cannot. Access terms not stated on the page.
  - Label: confirmed (abstract)

- **Romano, Lo, Liu, Chen, Walter (2026). Analyzing the Effects of Detected GNSS Spoofing Patterns on an Aircraft.** ION Pacific PNT 2026. https://web.stanford.edu/group/scpnt/gpslab/pubs/papers/Lo_ION_PPNT_2026_Spoof_Circles.pdf (opened 2026-12-17; slides/full text)
  - Found: uses Stanford's rfi.stanford.edu counts; spoofing grew in number and diversity in 2024-25 with new hotspots "such as Myanmar and India/Pakistan (fall 2024)"; share of flight minutes affected by spoofing fell 2024 to 2025. Simulation part: aircraft with an independent heading source avoided crashes.
  - Bears on us: context; confirms Myanmar and India-Pakistan as 2024-25 hotspots our ranking should show if judgeable there.
  - Label: confirmed

### Open monitoring tools and their stated limits
- **Stanford GPS Lab (Zixi Liu) (2025-2026). rfi.stanford.edu resources page.** https://rfi.stanford.edu/resources (opened 2026-12-17; page)
  - Found: interactive GNSS interference map; publishes jamming, spoofing and dashboard JSON via a Python tool on GitHub; current data provider AirNav Systems (earlier ADS-B Exchange, OpenSky, Airplanes.live); data licensed CC BY-NC 4.0. The page states no coverage limits.
  - Bears on us: opens a gap: a second open event set we could compare with our adsb.lol ranking; it publishes events but no "where we could not see" layer. Host refused from this machine (see log).
  - Label: confirmed

- **Barodzka (c. 2026). Inside GNSS column on ADS-B interference maps (author is founder of GPSPATRON, a detection vendor).** https://insidegnss.com/?p=197872 (opened 2026-12-17; page)
  - Found: public maps (GPSJAM, GPSwise on OpenSky) rely on NIC/NACp; they mainly see high-power interference, miss low-power local jammers, and time aggregation can colour a hex for a brief event. "ADS-B based maps show high-power GNSS disruption is occurring, where it recurs, and that the problem is growing."
  - Bears on us: context: agrees our ledger is an aircraft-altitude, high-power instrument. Vendor bias noted.
  - Label: likely (opinion column)

- **Rahman, Ellerbroek, Hoekstra (2024/25). Modelling ADS-B Reception Probability Using OpenSky Data.** Journal of Open Aviation Science 2(2). https://journals.open.tudelft.nl/joas/article/view/7895 (opened 2026-12-17; abstract): RE-OPENED, already cited in repo.
  - Found: reception probability from message update-interval distributions; "Only sensors with circular coverage are used". Distance, traffic and airport terms do not capture all interactions.
  - Bears on us: method to reuse: a per-cell reception model could separate "receiver can't hear" from "aircraft stopped reporting position" for finding O.
  - Label: confirmed (abstract)

- **Leonardi, Strohmeier, Lenders (2019). Jamming/Garbling Assessment and Possible Mitigations in the OpenSky Network.** 7th OpenSky Workshop, EPiC Series in Computing 67:85-96. https://art.torvergata.it/retrieve/e291c0d7-e958-cddb-e053-3a05fe0aa144/Jamming-Garbling_assessment_and_possible_mitigations_in_the_OpenSky_network.pdf (opened 2026-12-17; full text)
  - Found: 1090 MHz garbling loss rises with traffic ("The effect correlates positively with the number of aircraft in the coverage area"); as read, about 49% of OpenSky's coverage area was reached by only one sensor, so one ground 1090 MHz jammer could remove coverage there.
  - Bears on us: context for finding O: "aircraft vanish" can come from 1090 MHz loss or single-receiver fragility, not GNSS jamming. Single-sensor share is an early denominator-type statistic (Europe-focused, 2019).
  - Label: confirmed (number as read from the page; "likely" for the 49% figure's exact scope)

### Satellite-based RF interference detection (LEO GNSS receivers)
- **Murrian, Narula, Iannucci, Budzien, O'Hanlon, Psiaki, Humphreys (2020/21). First results from three years of GNSS Interference monitoring from Low Earth Orbit.** NAVIGATION (ION). https://rnl-data.ae.utexas.edu/datastore/papers/grid_papers/leo-interference_murrian.pdf (opened 2026-12-17; full text)
  - Found: FOTON receiver on the ISS, Mar 2017-Jun 2020; global likelihood-ratio survey on CINR. Persistent hotspots in the eastern Mediterranean, a weaker Libya-region hotspot from late 2019, and strong L2 interference over mainland China. "At L2, the interference is narrowband, whereas wideband matched-code interference was discovered at L1."
  - Bears on us: context / method: space sees interference regardless of air traffic, so it is the natural cross-check for regions our ADS-B ledger cannot judge (Libya is one).
  - Label: confirmed

- **Wu, D. L. (2024). GNSS Signal Jamming as Observed From Radio Occultation.** IEEE JSTARS 17:8642-8645. https://ntrs.nasa.gov/citations/20240011972 (opened 2026-12-17; abstract) and https://doaj.org/article/8b2114f786234bd588f383ab1fae6dae (opened; abstract)
  - Found: COSMIC-2 RO amplitude at a deeply occulted height (where the GNSS satellite is behind Earth, so any signal above noise is attributed to jamming); "a steady increase of the GPS jamming power since 2017", then a sharp drop after the Russia-Ukraine war began; regions Mediterranean, Middle East, Central Africa.
  - Bears on us: method to reuse and opens a gap: RO sees Central Africa, where our open ADS-B is near-blind.
  - Label: confirmed (abstract)

- **Yizengaw, E. (2024). The Impact and Sources of Radio Frequency Interference on GNSS Signals.** The Aerospace Corporation report OTR 2024-00456 (NSF PAR). https://par.nsf.gov/servlets/purl/10633535 (opened 2026-12-17; full text)
  - Found: COSMIC-2 1 Hz SNR from all passes, 2019-2024; an RFI index from SNR fluctuation (>3.0 = strong). Orbital detections over Yemen, northern Ethiopia/Eritrea, Sudan, Libya, Mali, Nigeria, Cameroon, Central African Republic, eastern China, Caribbean. In Africa RFI is "not a randomly occurring event" and persists across years; more at night; RFI creates "fake scintillation".
  - Bears on us: opens a gap (strongest one in this area): Sudan, Libya, Mali, CAR are exactly where adsb_ledger found no judgeable land. An open instrument already sees interference there.
  - Label: confirmed

- **Bostani Nezhad, Aalling Sørensen, Heiselberg, Bulow Pedersen (2026). Characterization of GNSS Interference in LEO over Europe.** AMOS 2026 (DTU). https://www.dtu.dk/english/-/media/institutter/space/behold-nyheder/2026/amos_gnss_interference-1.pdf (opened 2026-12-17; full text)
  - Found: C/N0 from GNSS receivers on Swarm, Sentinel-1A/C, -2C, -3A, -6A/B and Spire LEMUR-2, mainly Jan-May 2026 (Swarm and S1A since 2021). Jammed hexes rose from 530 (2023) to 1,779 (2026); about 4.7 dB lower mean C/N0 inside the European area of interest on Sentinel-1A; strong 24-hour cycle, worse at night. "The most significant increase and physical extent of the observed signal degradation happened after 2024."
  - Bears on us: method to reuse: Copernicus satellites' own GNSS receivers as interference sensors. Ironic link to gapwatch: the radar satellites we audit for coverage double as jamming sensors.
  - Label: confirmed

- **Boumeftah, Klimas, Karabulut Kurt (2026). Space-Based GNSS Radio Frequency Interference Detection Evaluation Through Multi-Satellite Data Integration.** arXiv:2606.14056. https://arxiv.org/pdf/2606.14056 (opened 2026-12-17; full text)
  - Found: open CYGNSS Level 1 delay-Doppler maps (NASA PO.DAAC), Oct-Dec 2025; noise in "forbidden zone" bins as RFI indicator. Seven satellites vs one: median detection latency 3 h 46 min to 48 min; 5-minute emitters intercepted 2.0% vs 11.5%; one region's onset confirmed 39 days earlier.
  - Bears on us: method to reuse; quantifies how sparse sampling misses short events: the same "denominator" logic applied to orbit.
  - Label: confirmed

- **Parra Ortega et al. (EUMETSAT) (Sept 2024). Assessing the impact of Radio Frequency Interference on GNSS Radio Occultation Measurements (slides).** https://www.cosmic.ucar.edu/sites/default/files/2024-09/11%20-%20ParraOrtega_M_2024.09.13.pdf (opened 2026-12-17; slides)
  - Found: compares predicted vs actually-delivered occultations (Metop GRAS 2021-2024, plus Sentinel-6, Spire, PlanetiQ via ROMEX); "clear increase in both missed and degraded occultations", especially Eastern Europe; "not all missions are equally affected by RFI".
  - Bears on us: method to reuse: "missed observations vs predicted" is the RO version of our finding O test (does interference remove data?). Here the answer appears to be yes for RO.
  - Label: confirmed (slides)

- **ESA NAVISP (2023). Detect interference from orbit on a wider scale (project EL2-117, Spire).** https://navisp.esa.int/news/article/detect-interference-from-orbit-on-a-wider-scale (opened 2026-12-17; page)
  - Found: Spire's existing RO/reflectometry nanosatellites, raw IF captures, detection and geolocation of GNSS jamming; groundwork for a commercial service.
  - Bears on us: context: the high-quality LEO interference product is commercial; open equivalents are the RO amplitude files below.
  - Label: confirmed

- **Spire Aviation (Turgeon, Pele, Cayphas) (Sept 2025). GNSS interference report: Russia, Part 4: Black Sea & Romanian airspace.** https://spire.com/blog/space-reconnaissance/gnss-interference-report-black-sea-romanian-airspace/ (opened 2026-12-17; page)
  - Found: satellite ADS-B integrity fields per hex (NACp=0 share); e.g. Bulgarian coast samples of 441 and 385 aircraft in May 2025; "false confidence in location is more dangerous than signal loss."
  - Bears on us: confirms Black Sea pattern; vendor blog (labelled as inference by the authors).
  - Label: likely

### Maritime GNSS interference from AIS
- **Winkel, Willems, O'Driscoll, Fernandez-Hernandez (2026). SeaSpoofFinder – Potential GNSS Spoofing Event Detection Using AIS.** arXiv:2602.16257. https://arxiv.org/html/2602.16257v1 (opened 2026-12-17; full text)
  - Found: free aisstream.io feed (land receivers, ~200 km), mid-Dec 2025 to mid-Feb 2026; two-stage detector requiring at least two vessels jumping to the same spot. Repeated relocation patterns around Kaliningrad, St Petersburg, the Black Sea, Murmansk, a rare Moscow-river episode. Authors call results "evidence-based hypotheses"; an apparent reporting gap may be coverage.
  - Bears on us: method to reuse (multi-vessel agreement = our multi-aircraft rule). Same denominator problem offshore.
  - Label: confirmed

- **Park, Son, Cho (2026). AIS-Based Maritime GNSS RFI Monitoring With Multi-Vessel Coherence and Communication-Integrity Artifact Mitigation.** arXiv:2603.11055. https://arxiv.org/pdf/2603.11055 (opened 2026-12-17; full text)
  - Found: Korean national AIS archive (966M messages, Nov-Dec 2024). Most raw "anomalies" were AIS artefacts (34% of vessels showed stale-retransmission artefacts). Final: 48 spoofing-consistent and 98 jamming-consistent "reporting-outage" events. No event-level ground truth, so precision/miss rates could not be computed.
  - Bears on us: method to reuse: it explicitly treats "reporting outage" as a jamming signature only after checking whole-feed reception, which is the control our finding-O test needs.
  - Label: confirmed

- **Uyanik, Grundhöfer, Belles Ferreres, Medina, Lass, Meinert, Ziebold (2024). The impact of radio frequency interference and spoofing on GNSS reliability at Baltic Sea.** NAVITEC 2024 (DLR). https://elib.dlr.de/213897 (opened 2026-12-17; abstract)
  - Found: reference stations plus a Rostock-Trelleborg ferry, Dec 2023-Apr 2024: "since Dec. 2023 the Baltic Sea region has experienced increased GPS interference."
  - Bears on us: context; ground-truth-type measurement for the Baltic.
  - Label: confirmed (abstract)

### Agency statements and official counts 2024-2026
- **EASA (3 July 2026). EASA updates Safety Information Bulletin on GNSS interference (SIB 2022-02R4).** https://www.easa.europa.eu/en/newsroom-and-events/news/easa-updates-safety-information-bulletin-gnss-interference (opened 2026-12-17; page): RE-OPENED (bulletin already cited); plus the weekly FIR table: https://www.easa.europa.eu/en/domains/air-operations/global-navigation-satellite-system-outages-and-alterations (opened; page, first 100k characters)
  - Found: R4 adds phraseology, EFB use, training and ATC capacity measures. The FIR table dated 14/10/2026 (as read) lists EUR, Asia (Yangon, Lahore, Bangkok, Delhi, Kabul, Karachi), MID (incl. Khartoum, Baghdad, Tehran, Cairo, Damascus) and AFI (Asmara, Mogadishu) FIRs.
  - Bears on us: opens a gap: EASA lists Khartoum, Asmara, Mogadishu FIRs, where our adsb_ledger found no or almost no judgeable land. A named region with no open-data check is a concrete, publishable contrast.
  - Label: confirmed (FIR list as read; table changes weekly)

- **ICAO Council / A42-WP/553 (Sept 2025). Infraction of the Chicago Convention by the Russian Federation: GNSS RFI.** https://www.icao.int/sites/default/files/Meetings/a42/Documents/WP/wp_553_en.pdf (opened 2026-12-17; full text)
  - Found: evidence from Estonia, Finland, Latvia, Lithuania, Poland, Sweden: 23,438 flights affected (Jan 2025) rising to 41,282 (Apr 2025); 365 operators from 45+ States Jan-Apr 2025; sources include ground/airborne campaigns and ADS-B integrity. "The Baltic, East and North Europe region is severely affected by GNSS RFI."
  - Bears on us: confirms Baltic ranking; gives an official monthly count we could compare against adsb.lol low-NIC flight counts for the same FIRs (calibration).
  - Label: confirmed

- **ICAO (3 Oct 2025). ICAO Assembly condemns GNSS radio frequency interference originating from DPRK and Russian Federation.** https://www.icao.int/news/icao-assembly-condemns-gnss-radio-frequency-interference-originating-dprk-and-russian (opened 2026-12-17; page)
  - Found: two Assembly resolutions; reaffirms A41-8; "urgently called upon them to comply strictly with their obligations under the Convention."
  - Bears on us: context.
  - Label: confirmed

- **ICAO, ITU, IMO (25 March 2025). Protect satellite navigation from interference, UN agencies urge.** https://www.icao.int/news/protect-satellite-navigation-interference-un-agencies-urge (opened 2026-12-17; page); and **ITU (2025-2026). Harmful Interference to RNSS (RRB decisions page).** https://www.itu.int/harmful-interference-to-rnss/ (opened; page)
  - Found: five recommended actions, including interference reporting mechanisms. ITU page compiles RRB 97th-101st meeting decisions under Resolution 676 (WRC-23); latest quoted: "The current interference situation had severely impacted on safety of life services and a solution was urgently required."
  - Bears on us: context; reporting mechanisms are what the open ledger partly substitutes for where states don't report.
  - Label: confirmed

- **EASA-EUROCONTROL workshop (7-8 July 2026). Satellite Navigation Under Threat (slides).** https://www.eurocontrol.int/system/files/2026-07/gnss-rfi-workshop_slides_final.pdf (opened 2026-12-17; slides)
  - Found (as read): Boeing GPS Event Monitor on 777/787 fleets, about 30% of 305,510 flight legs showed GPS interference symptoms; Sofia FIR yearly RFI reports 2022-2026; PANSA monthly totals; Hungarocontrol "Pilot reporting ratio varies between 2.6% - 8.1%"; EUROCONTROL planning a monitoring service on Aireon data.
  - Bears on us: context and opens a gap: pilot reports capture a small fraction of affected flights, so report-based maps undercount; onboard fleet data has no ground-receiver denominator problem but is not open.
  - Label: likely (figures read from slide text; some charts unreadable)

- **IATA & EASA (2025). Joint press release from the Cologne GNSS workshop.** https://www.iata.org/en/pressroom/2025-releases/2025-06-18-01/ (opened 2026-12-17; page)
  - Found: GPS signal-loss events up 220% from 2021 to 2024 (IATA FDX). "GNSS disruptions are evolving in terms of both frequency and complexity."
  - Bears on us: context.
  - Label: confirmed

- **IFATCA AFM (Nov 2026). AASPG/2-IP/02: GNSS RFI and operational resilience, ATM perspectives (ICAO AFI).** https://www.icao.int/sites/default/files/ESAF/MeetingDocs/2026/AASPG%20-%20Second%20Meeting%202026/IPs%20-%20ENG/AASPG2-IP02-GNSS-RFI-and-Ops-resilience-ATM-perspectives.pdf (opened 2026-12-17; full text)
  - Found: no African RFI statistics at all; one documented case, spoofing around the Goma TMA since May 2024; monitoring equipment and specialists constrained by budget; recommends regional reporting.
  - Bears on us: confirms the African blind spot from the regulators' side: there is no official count to compare against either.
  - Label: confirmed

## Where our results sit against this literature
- Already known: low-NIC ratios as a jamming proxy and multi-aircraft position jumps as a spoofing proxy (Felux et al. 2025; Aireon 2025; Park et al. 2026). Our ranking matching EASA's named regions is consistent with all of them and with ICAO's Baltic counts (A42-WP/553).
- Already known qualitatively: open ADS-B cannot see where there are no receivers or no traffic (Felux et al. 2025; Aireon 2025 "areas without traffic may go unobserved"; Leonardi et al. 2019 single-sensor share). Likely new: a measured judgeable-land share per country, contrasting crisis countries (7-15%) with Europe (84-93%). Not found in my search.
- Likely new: setting EASA's own FIR list against judgeability. EASA names Khartoum, Asmara and Mogadishu FIRs; our ledger can judge almost none of Sudan. Not found in my search.
- Independent open evidence that interference exists where we are blind: COSMIC-2 SNR shows persistent RFI over Sudan, Libya, Mali, CAR, Eritrea/Ethiopia, Yemen (Yizengaw 2024) and RO amplitude shows Central Africa (Wu 2024). So "no ADS-B signal" there is absence of instrument, not absence of jamming. This strengthens finding K's framing.
- Finding O (jamming does not hide aircraft): no published direct test found. Related evidence points both ways: Aireon (2025, 2026) shows jammed aircraft keep transmitting but without position (FTC0) or with track breaks, which in a position-only archive could look like disappearance; EUMETSAT slides show RO observations do go missing under RFI; Park/Son/Cho (2026) treat reporting outages as a jamming signature after controlling for whole-feed reception. Our "not supported" result is consistent with the ADS-B side only if adsb.lol keeps position-less aircraft or if we measured presence, not positions. This needs checking before we publish O.
- Possible disagreement: Park, Lee, Son (2026) found >99% of track-consistency anomalies carried high quality indicators. Our low-NIC metric is therefore blind to most spoofing. Our denominator should be described as "judgeable for jamming", not "for interference".
- Fleet mix confound: Pleninger et al. (2025) show NIC response differs by aircraft type; low-NIC shares between Europe and crisis countries could differ partly from fleet mix. Not yet controlled in adsb_ledger.
- Gapwatch link (new angle): Sentinel-1A/1C GNSS receivers are themselves interference sensors (Bostani Nezhad et al. 2026). The same satellites we audit for radar coverage record jamming over Europe.

## Active now (2025-2026)
- Space-based ADS-B spoofing detection (Aireon/FrontierSI white paper Apr 2026; DLR PROBA-V archive, SHaRC Jan 2026; Spire's Russia report series 2025). Commercial and closed data mostly. Our distinct niche: the open, reproducible archive plus an explicit "where this can't see" layer.
- Track-consistency spoofing detection on crowdsourced ADS-B (Park, Lee, Son, arXiv Jun/Aug 2026, Northeast Asia). Distinct for us: run the same idea on the open adsb.lol archive and report what fraction of spoofing events fall outside low-NIC cells, per region, with our denominator.
- LEO receivers as interference sensors: DTU AMOS 2026 (Copernicus satellites over Europe), CYGNSS constellation study (arXiv Jun 2026), COSMIC-2 SNR (Aerospace 2024), RO amplitude (NASA 2024). Most focus Europe or methods. Distinct for us: a crisis-country ledger built from open RO amplitude for places ADS-B cannot judge, scored against EASA's list.
- AIS spoofing detection with multi-vessel agreement (SeaSpoofFinder Feb 2026; Korean AIS Mar 2026). Both say ground truth is missing.
- Agencies: EASA SIB 2022-02R4 (Jul 2026) with weekly FIR table; EASA-EUROCONTROL workshop (Jul 2026); EUROCONTROL monitoring service on Aireon data planned; ITU RRB 101st meeting (2026); ICAO A42 resolutions (Oct 2025); ICAO AFI meetings (Nov 2026) asking for African reporting. Norway's Nkom adding two Finnmark monitoring stations in 2026 (Barents Observer, 22 May 2026, https://www.thebarentsobserver.com/news/norway-boosts-gps-jamming-detection-amid-russian-escalation/451004, opened; page).
- Stanford rfi.stanford.edu publishes JSON event files (CC BY-NC). A future cross-check for our ranking if the host is allowed.

## Candidate directions (new or deeper)

- **Second instrument where ADS-B is blind: an open radio-occultation interference ledger.**
  Question: in country-quarters where open ADS-B cannot judge interference (Sudan, Chad, Libya, Mali, Somalia, Eritrea), does open RO amplitude show interference above matched controls? Why it matters: turns "we can't see" into "a second free instrument can", and tests whether EASA's African FIR listings are visible in any open data. Data: Registry of Open Data on AWS, bucket `gnss-ro-data`, `contributed/v2.0/gnssro_cosmic2_ucar_l1b/` (2019-10 to 2025-07, about ±45° latitude) and `gnssro_spire_ucar_l1b/` (2020 to 2025-07, global incl. Baltic/Finnmark). One file inspected: it holds "calibrated excess phase and amplitude data" per occultation. Host https://gnss-ro-data.s3.amazonaws.com → 200 at 20:59:48 UTC and listing OK at 21:00:25 UTC. Unverified: whether L1b profiles reach the deeply occulted heights Wu (2024) used; Yizengaw's 1 Hz all-pass SNR files are on UCAR CDAAC (data.cosmic.ucar.edu → blocked, 000 at 20:59:49 UTC). Feasibility gate first: if L1b amplitudes stop above the noise-floor height, use the alternative measure "missed/degraded occultations vs neighbours" (EUMETSAT method). Pre-registerable test: H1: per-country-quarter share of COSMIC-2 occultations with anomalous low-height noise amplitude is higher in EASA-listed African/MID FIRs that adsb_ledger rates unjudgeable than in same-latitude control countries with no EASA listing (one-sided permutation over countries, p<0.05, effect ≥1.5x). H2 (agreement where both see): Spearman between RO anomaly share and adsb_ledger low-NIC share across judgeable countries ≥0.5. Control: same metric 2019Q4-2021Q4 (pre-Feb 2022) and quiet ocean boxes. Reuses: gapwatch per-country-quarter ledger and country polygons; adsb_ledger judgeability table; access_ledger style for "instrument dark" reporting. Safety: country-quarter aggregates only; no source localisation (the papers that localise are not followed). Novelty: prior art exists for the detection (Wu 2024; Yizengaw 2024; Parra Ortega 2024); a joint ADS-B-plus-RO judgeability ledger scored against EASA's list is likely new (not found).

- **"Named but unjudgeable": EASA FIR list vs open-data judgeability.**
  Question: of the FIRs EASA lists in its weekly table, what share can open ADS-B judge, and how does it differ by ICAO region (EUR vs ASIA vs MID vs AFI)? Why it matters: makes finding K concrete with the regulator's own list. Data: adsb.lol daily archive (GitHub releases of adsblol/globe_history_*; the repo already uses it; from this machine github.com returned 403 at 20:59:48 UTC, so run where the repo's pipeline reaches it); EASA FIR table (www.easa.europa.eu → curl blocked, 000 at 20:59:49 UTC; readable via the web reader, so transcribe the dated table by hand into the repo with the date); FIR boundaries need an open source (none tested here; fall back to country polygons for the FIR's state). Pre-registerable test: H: median judgeable-area share of listed AFI+MID FIRs < 25% while listed EUR FIRs > 75%; measure as in adsb_ledger (cells with ≥N distinct aircraft per day); threshold fixed before running; control: unlisted FIRs in the same regions. Reuses: adsb_ledger judgeability grid. Safety: FIR/country aggregates. Novelty: likely new (not found).

- **Redo finding O with position-less and kinematic signatures.**
  Question: inside low-NIC cells, do aircraft disappear, or keep transmitting without positions/with track breaks? Why: Aireon (2025, 2026) shows FTC0 and track discontinuities under jamming; a position-only archive would count those as "gone". Data: adsb.lol traces (as above; check whether the archive stores position-less entries or only positions: if only positions, the test becomes "gap length distribution"). Pre-registerable test: H: in-track gaps >60 s at cruise altitude are at least 2x more frequent per flight-hour in low-NIC cells than in matched cells with similar receiver count and traffic (match on reception probability using the Rahman et al. update-interval method), same days. Control: same cells on days with no low-NIC signal; and 1090 MHz garbling control via traffic density (Leonardi et al. 2019). Reuses: adsb_ledger, the pre-registered O test. Safety: country/grid aggregates. Novelty: no direct prior test found; related signatures in Aireon (2025) and Park/Son/Cho (2026, AIS).

- **How much spoofing does a low-NIC ledger miss? Track-consistency on open data.**
  Question: what share of multi-aircraft position-jump events (Park, Lee, Son 2026 method) fall in cells our low-NIC metric rated clean, by region (Baltic, Black Sea, Myanmar, India-Pakistan, Iraq/Iran)? Why: their result (>99% of anomalies with high quality indicators) implies our jamming denominator is not a spoofing denominator. Data: adsb.lol archive (as above). Pre-registerable test: H: ≥50% of confirmed multi-aircraft jump events fall in cells with low-NIC share below our flag threshold; timing-artefact control by requiring track inconsistency at two or more receivers. Reuses: adsb_ledger loader and grid. Safety: report counts per country-month; do not publish jump target points or fitted circles (those would localise transmitters). Novelty: method prior art (Park et al. 2026; Felux et al. 2025); the "missed by NIC" share on open global data is likely new.

## Seen, not read
- Lo et al., ION PPNT/ITM papers beyond those opened (Lo ION ITM 2026 is already cited in repo) https://web.stanford.edu/group/scpnt/gpslab/pubs/papers/Lo_ION_ITM_2026_Observations_of_Spoofing.pdf
- Leroy et al., "GNSS radio occultation data in the AWS cloud" https://data.ucar.edu/dataset/d3f30641-e635-4390-a11b-01368b94b20d
- Murrian et al., ION GNSS+ 2019 preliminary version https://radionavlab.ae.utexas.edu/wp-content/uploads/murrian_ion_gnss_2019.pdf
- ICAO APAC SRWG10 2026, "Updates on GNSS RFI matters and its future management" https://www.icao.int/sites/default/files/APAC/Meetings/2026/2026%20SRWG10/3-Working%20Papers/WP13_ICAO-AI.6.2-Updates-on-GNSS-RFI-matters-and-its-future-management.pdf
- ICAO AFI 2026 GNSS RFI procedure https://www.icao.int/sites/default/files/WACAF/MeetingDocs/2026/AFI%20Regional%20Workshop%20on%20Spectrum/English/2026-5-AFI-GNSS-RFI-Procedure-EN.pdf
- EUROCONTROL, "GNSS Vulnerabilities and Emerging Threats" (ICAO MID workshop 2026) https://www.icao.int/sites/default/files/MID/MeetingDocs/2026/GNSS%20%26%20PBN%20Workshop/Documentation/GNSS%20Vulnerabilities%20and%20Emerging%20Threats-EUROCONTROL.pdf
- IATA Safety Risk Assessment, GNSS Interference V6 https://ic.iata.org/sites/default/files/iata_sih_document_attachment/IATA%20Safety%20Risk%20Assessment%20-%20GNSS%20Interference%20V6.pdf
- Aireon white paper, GPS Interference (May 2024) https://aireon.com/wp-content/uploads/2024/05/Aireon-White-Paper_GPS-Interference_May2024.pdf
- Traficom (Finland) interference statistics page https://tieto.traficom.fi/en/statistics/satellite-navigation-service-interference-finland (opened via web reader; table had no labels/dates, so no claim rests on it)
- Transportstyrelsen (Sweden), 4 Sept 2025 news on Baltic GPS interference https://www.transportstyrelsen.se/sv/om-oss/pressrum/nyhetsarkiv/2025/kraftig-okning-av-gps-storningar-i-ostersjon/ (opened; figures only in a graphic)
- The Diplomat, "GPS jamming in Myanmar" (undated as read) https://thediplomat.com/2024/10/gps-jamming-in-myanmar
- Liu, Lo, Walter (2022) and Liu et al. (2025, NAVIGATION 72(3)) on locating interference sources from ADS-B (opened; deliberately not used as directions because they localise emitters) https://web.stanford.edu/group/scpnt/gpslab/pubs/papers/Liu_ION_ITM_2022_ADSB.pdf , https://navi.ion.org/content/72/3/navi.716
- UT Austin RNL, "Interference in European Skies" (Sept 2025; cites an ICAO figure of ~123,000 flights) https://radionavlab.ae.utexas.edu/?p=5108 (opened; secondary)
- Zeng et al. (2026) IEEE COMST survey on UAV GNSS jamming/spoofing https://cs.newpaltz.edu/~lik/publications/Yejia-Zeng-IEEE-CST-2026.pdf (opened; not relevant to open-data monitoring)

## Reachability log
| UTC time | URL | result |
|---|---|---|
| 2026-12-17 20:59:48 | https://github.com/adsblol/globe_history_2026/releases | 403 (likely proxy; repo pipeline already reaches this archive by its own route) |
| 2026-12-17 20:59:48 | https://api.github.com/repos/adsblol/globe_history_2026/releases?per_page=1 | 403 |
| 2026-12-17 20:59:48 | https://opensky-network.org/ | 000, blocked by proxy |
| 2026-12-17 20:59:48 | https://s3.opensky-network.org/ | 000, blocked by proxy |
| 2026-12-17 20:59:48 | https://gnss-ro-data.s3.amazonaws.com/?list-type=2&max-keys=5 | 200 (listing and one COSMIC-2 L1b file downloaded at 21:00) |
| 2026-12-17 20:59:49 | https://registry.opendata.aws/gnss-ro-opendata | 000 from curl (page read via web reader) |
| 2026-12-17 20:59:49 | https://data.cosmic.ucar.edu/gnss-ro/cosmic2/ | 000, blocked |
| 2026-12-17 20:59:49 | https://cdaac-www.cosmic.ucar.edu/ | 000, blocked |
| 2026-12-17 20:59:49 | https://www.easa.europa.eu/en/domains/air-operations/global-navigation-satellite-system-outages-and-alterations | 000 from curl (page read via web reader) |
| 2026-12-17 20:59:49 | https://podaac-opendap.jpl.nasa.gov/ | 000, blocked (CYGNSS L1 would also need Earthdata login) |
| 2026-12-17 20:59:50 | https://archive.podaac.earthdata.nasa.gov/ | 000, blocked |
| 2026-12-17 20:59:50 | https://gpsjam.org/ | 000, proxy 403 |
| 2026-12-17 20:59:50 | https://rfi.stanford.edu/ | 000, proxy 403 (page read via web reader) |
| 2026-12-17 20:59:50 | https://stream.aisstream.io/ | 000, proxy 403 |
| 2026-12-17 20:59:51 | https://tieto.traficom.fi/... | 000, proxy 403 |
| 2026-12-17 20:59:51 | https://spire.com/ | 000, proxy 403 |
| 2026-12-17 21:00:25 | gnss-ro-data bucket prefixes gnssro_cosmic2_ucar_l1b (2019-2025/07) and gnssro_spire_ucar_l1b (2020-2025/07) | 200, listed; no 2026 folders present |
