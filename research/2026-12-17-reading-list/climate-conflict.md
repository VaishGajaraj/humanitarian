# Climate-conflict research, its critiques, and the measurement problems under it

All sources below were opened in this session (2026-12-17) unless listed under "Seen, not read".

## Reading list

### A. Rainfall products disagree, and results move with the product

- **Michler, J.D., Josephson, A., Kilic, T., Murray, S. (2020-21; arXiv v3). Estimating the Impact of Weather on Agriculture.** arXiv:2012.11768. https://ar5iv.labs.arxiv.org/html/2012.11768 (opened 2026-12-17; full text, first ~100k characters)
  - Found: across household panels in sub-Saharan Africa, CHIRPS, ARC2 and TAMSAT give similar weather-yield estimates; ERA5 and MERRA-2 report more rain and can give different estimates. "In some cases, data drawn from these different products result in opposite signs for coefficients on rainfall metrics." Temperature products agree closely. No ground truth at household locations.
  - Bears on us: method to reuse + confirms the general phenomenon: sign flips by rainfall product are documented for crop yields; our Euphrates/Tigris result (link in PERSIANN-CDR and CHIRPS, not CMORPH-CDR) is the same phenomenon in a conflict outcome. Their "temperature agrees, rainfall doesn't" pattern gives us a ready negative control.
  - Label: confirmed

- **Josephson, A., Michler, J.D., Kilic, T., Murray, S. (2024). The Mismeasure of Weather: Using Remotely Sensed Earth Observation Data in Economic Contexts.** arXiv:2409.07506. https://arxiv.org/html/2409.07506v1 (opened 2026-12-17; full text, first ~100k characters)
  - Found: nine remotely sensed weather products disagree substantially for the same places and dates; "One can completely reverse the ordering of coefficient size across EO products". The authors ask researchers to justify the product choice and test results across alternatives.
  - Bears on us: confirms + method to reuse: supports making "run on every product, report agreement" the default in climate_extremism rather than a robustness footnote.
  - Label: confirmed

- **Khalifa, S., Henning, C.H.C.A. (2020). If there is a stable relationship between climate change and civil war in sub-Saharan Africa? A replication study of Miguel et al. (2004).** University of Kiel, Agricultural Policy Working Paper WP2020-02. https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00002158/WP2_SherinK.pdf (opened 2026-12-17; full text)
  - Found: the original rainfall-instrumented growth-conflict result reproduces, but with a World Bank Climate Change Knowledge Portal rainfall series in place of GPCP the result is unstable; "The results appear to be sensitive to changes in data sources that use different methods of making the data available." The two rainfall series correlate at 0.64 (page as read).
  - Bears on us: closest prior art I found to "a climate-conflict result changes with the rainfall dataset". It is a working paper, a two-product comparison and a country-year design; ours is a pre-registered three-product sub-national test in Euphrates/Tigris.
  - Label: confirmed (working paper, not peer-reviewed)

- **Dahm, R., Meijer, K., Kuneman, E., et al. (2023). What climate? The different meaning of climate indicators in violent conflict studies.** Climatic Change 176, 145. https://link.springer.com/10.1007/s10584-023-03617-x (opened 2026-12-17; full text)
  - Found: reviews 32 quantitative climate-conflict studies (2004-2020); most indicators measure variability, not change, and often do not match the causal pathway claimed. They do not re-run anything: "We refrain from replicating and reanalyzing the original data used in these studies." They name conflict-dataset choice as one source of divergence.
  - Bears on us: opens a gap: the review flags indicator choice but does not test product choice; a cross-product re-run of a standard design is not in this review.
  - Label: confirmed

- **Tarek, M., Brissette, F., Arsenault, R. (2021). Uncertainty of gridded precipitation and temperature reference datasets in climate change impact studies.** Hydrology and Earth System Sciences 25, 3331-3350. https://hess.copernicus.org/articles/25/3331/2021/hess-25-3331-2021.html (opened 2026-12-17; full text, first ~100k characters)
  - Found: over 1,145 African catchments, nine precipitation datasets produced streamflow-projection "uncertainty that was equal to or larger than that related to GCMs for most of the streamflow metrics". "The choice of a reference dataset can therefore be critical to climate change impact studies". Temperature choice mattered little.
  - Bears on us: context: in Africa the observational product can matter as much as the climate model. Same temperature-is-stable control as Michler et al.
  - Label: confirmed

### B. Validation of products in our regions (Africa, Syria/Iraq neighbourhood, arid basins)

- **Qurishi, S.M., Al-Areeq, A.M., Sharif, H.O., Chowdhury, S. (2026). Assessing the Reliability of Multi-Source Gridded Precipitation Products ... Helmand River Basin, Afghanistan.** Remote Sensing 18, 3662. https://mdpi-res.com/d_attachment/remotesensing/remotesensing-18-03662/article_deploy/remotesensing-18-03662.pdf (opened 2026-12-17; full text)
  - Found: against 18 gauges in an arid-semi-arid basin, MSWEP and ERA5-Land best, CHIRPS (v3) strong at monthly/seasonal scale, IMERG and PERSIANN-CDR moderate; "CMORPH and GPCC Products were the least reliable", with CMORPH persistently underestimating and weakest at rain/no-rain detection.
  - Bears on us: opens a gap: in an arid basin like the Euphrates/Tigris, the one product where our rainfall-fighting link vanished (CMORPH-CDR) is the one this study rates least reliable. That does not make the link real, but it means the CMORPH null cannot be read as evidence against it without a gauge or independent check. Not our region; analogy only.
  - Label: confirmed (for Helmand); likely (as an analogy for Euphrates/Tigris)

- **Alsilibe, F., Bene, K., Bilal, G., Alghafli, K., Shi, X. (2023). Accuracy Assessment and Validation of Multi-Source CHIRPS Precipitation Estimates ... Barada Basin, Syria.** Remote Sensing 15(7), 1778. https://www.mdpi.com/2072-4292/15/7/1778 (opened 2026-12-17; full text, first ~100k characters)
  - Found: against 12 gauges (2000-2020), CHIRPS v2 is good seasonally (wet-season correlation 0.79, page as read) but "CHIRPS exhibited poor performance (inland pentads) in reproducing precipitation amounts at finer temporal scales"; only about 20% of in-situ events detected.
  - Bears on us: method to reuse: our Euphrates/Tigris test should stay at seasonal/monthly aggregation; daily or pentad versions would mostly test product noise.
  - Label: confirmed

- **Bagiliko, J., Stern, D., Ndanguza, D., Torgbor, F.F. (2025). Validation of satellite and reanalysis rainfall products against rain gauge observations in Ghana and Zambia.** arXiv:2501.14829v4. https://arxiv.org/html/2501.14829v4 (opened 2026-12-17; full text, first ~100k characters)
  - Found: CHIRPS, TAMSAT, CHIRP, ENACTS, ERA5, AgERA5, PERSIANN-CDR against 38 gauges; no product best everywhere; gauge-blended products (ENACTS, CHIRPS, TAMSAT) often better; heavy rain almost never detected; "Bias correction is strongly recommended due to varying bias levels across rainfall summaries."
  - Bears on us: context: confirms that which product "wins" is place- and metric-specific, so a single-product climate-conflict result is fragile by default.
  - Label: confirmed

- **Houngnibo, C.M.M., Minoungou, B., Traore, S.B., Maidment, R.I., Alhassane, A., Ali, A. (2023). Validation of high-resolution satellite precipitation products over West Africa for rainfall monitoring and early warning.** Frontiers in Climate 5. https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2023.1185754/full (opened 2026-12-17; full text, first ~100k characters)
  - Found: of nine products (incl. CMORPH v1.0, PERSIANN-CCS-CDR, IMERG, TAMSAT), five "performed reasonably well, regardless of West African climate zones and rainy season period" (IMERG-Final, MSWEP, RFE2, ARC2, TAMSAT); CMORPH and PERSIANN-CCS-CDR are not among them. Reference grid partly includes CHIRPS, so it is not fully independent.
  - Bears on us: context for Mali/Sahel pairs in climate_extremism: TAMSAT would be a stronger third product there than CMORPH, but its host is blocked here (see log).
  - Label: confirmed

- **Funk, C., Peterson, P., Harrison, L., et al. (2026). The Climate Hazards Center Infrared Precipitation with Stations, version 3 (CHIRPS3).** Scientific Data, doi:10.1038/s41597-026-07096-4. https://pubs.usgs.gov/publication/70275364 (opened 2026-12-17; abstract page)
  - Found: CHIRPS3 extends to 60°S/N, uses a new variance-preserving infrared method, many more station sources, and a gauge-undercatch correction; CHIRP3 reproduces means and variance better than CHIRP2 in twelve dense-gauge regions.
  - Bears on us: method to reuse: our CHIRPS result was on CHIRPS v2 (assumed; check the repo). A re-run on v3 is a cheap, pre-registerable replication: if the Euphrates/Tigris link survives v2 to v3, that is one more independent-ish look.
  - Label: confirmed (abstract)

### C. The ground network is thin and shrinking, worst where there is war

- **Su, J., Miao, C., Zwiers, F., Beck, H., Jones, P., et al. (2026). Precipitation observing network gaps limit climate change impact assessment.** Nature 652 (2 April 2026). https://ora.ox.ac.uk/objects/uuid:ddd49546-348c-4fef-9ee0-4ff8b1c76b34/files/rsf268738n (opened 2026-12-17; full text, accepted version)
  - Found: 245,368 stations from 15 daily gauge datasets; "only 13.4% of the global land surface meets the World Meteorological Organization requirements" for annual precipitation monitoring; station totals decline on most continents outside Asia and North America; Africa density 0.09 (long-record 0.02) stations per 1,000 km2; about 38.7% of Africa is high priority for new gauges (page as read). For Africa, "the scarcity of rain gauge data makes it impossible to evaluate the accuracy of satellite-based precipitation products". War is not analysed; conflict is mentioned only generally.
  - Bears on us: confirms the continental picture; opens a gap: no per-country, conflict-linked quantification in this paper.
  - Label: confirmed

- **Jaime, C., Scholz, C., Young, A., Coughlan de Perez, E., van Aalst, M. (2025). Weathering Conflict: Impacts and Solutions for Protecting Hydrometeorological Infrastructure during Armed Conflict.** Weather, Climate, and Society 17, 1089-1108, doi:10.1175/WCAS-D-25-0073.1. https://www.knmi.nl/research/publications/weathering-conflict-impacts-and-solutions-for-protecting-hydrometeorological-infrastructure-during-armed-conflict (opened 2026-12-17; abstract); also https://research.utwente.nl/en/publications/weathering-conflict-impacts-and-solutions-for-protecting-hydromet/ (opened; abstract)
  - Found: 17 expert interviews plus a quantitative link between missing station reports and conflict events within 5 km of stations; "conflict limits the collection, protection, and storage of hydrometeorological observations"; infrastructure "directly destroyed and damaged by armed groups". Sudan, Colombia and Cameroon named as examples. The abstract gives no effect sizes or data sources.
  - Bears on us: prior art exists for "conflict causes missing station reports". Our open GHCN-Daily gauge-day drop in Mali and Euphrates/Tigris after armed-group onset agrees in direction. What looks distinct for us is an open, per-country, long-run ledger tied to how the satellite products then behave.
  - Label: confirmed (abstract only; quantitative result not seen)

- **Kidd, C., Becker, A., Huffman, G.J., Muller, C.L., Joe, P., Skofronick-Jackson, G., Kirschbaum, D.B. (2017). So, how much of the Earth's surface is covered by rain gauges?** Bulletin of the American Meteorological Society 98(1), 69-78. https://pmc.ncbi.nlm.nih.gov/articles/PMC6039978 (opened 2026-12-17; full text)
  - Found: "only 1.6% of the Earth's surface lies within 10 km of a rain gauge" (GPCC holdings); continental interiors of Africa among the deficient areas. Gives two snapshots (2013, 2015), not a decline series.
  - Bears on us: context; classic baseline figure.
  - Label: confirmed

- **IPCC AR6 WGII (2022). Chapter 9 (Africa), Figure 9.15.** https://www.ipcc.ch/report/ar6/wg2/figures/chapter-9/figure-9-015 (opened 2026-12-17; figure page)
  - Found: "Large regions of Africa lack regularly reporting and quality-controlled weather station data." Panel b shows operational/quality-controlled stations dropping from around 1998, attributed mainly to shrinking networks in a subset of countries.
  - Bears on us: confirms the decline exists and is country-concentrated: which countries is the open question our ledger could answer from open data.
  - Label: confirmed

- **van Deelen, G. (2025). Building better weather networks.** Eos (AGU), 27 Oct 2025. https://eos.org/features/building-better-weather-networks (opened 2026-12-17; page)
  - Found (journalism citing WMO/World Bank): Africa has less than a third of the stations it once had; Chad reported 3% of GBON-required surface observations as of Oct 2024; Rwanda's reporting stations fell from over 50 to under 10 after 1994 and took about 15 years to recover (page as read). "Today, the continent has the least dense weather observation network in the world."
  - Bears on us: context; the Rwanda recovery-time figure is a useful prior for how long post-conflict gauge gaps last.
  - Label: likely (secondary reporting)

- **RIMES with UNDP Iraq (2022). Institutional Survey and Assessment Report on Drought Early Warning System in Iraq.** https://www.undp.org/sites/g/files/zskgke326/files/2024-06/institutional_survey_assessment_report_on_drought_early_warning_system_in_iraq.pdf (opened 2026-12-17; full text, first ~100k characters)
  - Found: "Total number of observation stations are inadequate."; Iraq 41 met stations of which 2 automated, KRG 27 AWS plus 7 manual (page as read; counts not fully consistent in the report); "Gaps in data storage; spatially and temporally, data is not full and continuous." Data held mostly in Excel.
  - Bears on us: confirms that Iraq's national gauge data exists but is not flowing to open archives: consistent with our near-zero GHCN-Daily days there. Satellite products in Iraq are therefore largely unanchored.
  - Label: confirmed

### D. Conflict-event data: which events get counted, and where

- **Raleigh, C., Kishi, R., Linke, A. (2023). Political instability patterns are obscured by conflict dataset scope conditions, sources, and coding choices.** Humanities and Social Sciences Communications 10. https://link.springer.com/10.1057/s41599-023-01559-4 (opened 2026-12-17; full text; title/authors from the search listing for the same DOI)
  - Found: automated datasets (GDELT, ICEWS) show false positives, duplicates and centroid geolocation; "automated data are not a valid or reliable source of conflict data". ACLED and UCDP-GED differ mainly by definition; English-language international sourcing misses local events. Mexico 2021 civilian deaths: 6,739 (ACLED) vs 28 (UCDP-GED), page as read.
  - Bears on us: context: written by ACLED's team; UCDP disputes it (next entry).
  - Label: confirmed

- **Öberg, M., Yilmaz, M.C. (2025). Measurement issues in conflict event data: Addressing some misconceptions about what drives differences between human-coded event datasets.** Research & Politics 12, doi:10.1177/20531680251362440. https://doaj.org/article/a9fe5df517e34e3288fefc54086af44f (opened 2026-12-17; abstract). See also Öberg (2025) "Measurement Sophistry", UCDP Paper 10, https://www.uu.se/download/18.36bffe6319600fdecbe10659/1744011582573/%C3%96berg_2025_Mesurement_Sophistry_UCDP_paper_10.pdf (opened; full text)
  - Found: differences between ACLED and UCDP "are not primarily due to differences in sourcing or inclusion thresholds" but to auxiliary coding rules, source-evaluation standards and misrepresentation of UCDP data.
  - Bears on us: context: UCDP GED is deliberately narrow (organized lethal violence); our "deaths where radar was dark" and climate tests inherit that scope. State it in every result.
  - Label: confirmed

- **Hammond, J., Weidmann, N.B. (2014). Using machine-coded event data for the micro-level study of political violence.** Research & Politics 1(2), doi:10.1177/2053168014539924. https://kops.uni-konstanz.de/entities/publication/cd1512fc-1853-4302-9829-cb83f47cbbcb (opened 2026-12-17; abstract)
  - Found: GDELT's correlation with two hand-coded datasets is modest; "at the local level major issues of geographic bias exist in how events are reported."
  - Bears on us: classic baseline for the GDELT-vs-UCDP direction; a 2020s update for Sahel/Iraq was not found in my search.
  - Label: confirmed (abstract)

- **Stundal, L., Bagozzi, B.E., Freeman, J.R., Holmes, J.S. (2023). Human Rights Violations in Space: Assessing the External Validity of Machine-Geocoded versus Human-Geocoded Data.** Political Analysis 31(1). https://www.cambridge.org/core/product/2C4EBBD7DC2B0F5536097A08AF9423B3/core-reader (opened 2026-12-17; full text, first ~100k characters)
  - Found: in Colombia (FARC, 2002-2009), validated against an independent local source, ICEWS and UCDP GED are "comparable in terms of external validity"; both under-report for the same reasons (population, ruggedness); ICEWS's noisier geolocation is offset by better recall.
  - Bears on us: method to reuse: validate both machine and human event sets against an independent third set, rather than treating one as truth. Contradicts a blanket "machine-coded is unusable" view (Raleigh et al.).
  - Label: confirmed

- **Joshi, D., Werum, R., Hazelwood, D., Ratcliff, S., Samal, A., Soh, L.-K. (2025). Deduplication of the media-based event databases.** Journal of Computational Social Science 8(3). https://ideas.repec.org/a/spr/jcsosc/v8y2025i3d10.1007_s42001-025-00409-4.html (opened 2026-12-17; abstract)
  - Found: multi-outlet reporting duplicates GDELT events; a deduplication method "better aligns GDELT with other event databases" (ACLED, ICEWS).
  - Bears on us: method to reuse: any GDELT count we compare with UCDP must be deduplicated first, or the comparison measures press attention.
  - Label: confirmed (abstract)

- **Vesco, P., Randahl, D., Hegre, H., Högbladh, S., Yilmaz, M.C. (2024). The Underreported Death Toll of Wars: A Probabilistic Reassessment from a Structured Expert Elicitation.** arXiv:2409.08779. https://arxiv.org/pdf/2409.08779 (opened 2026-12-17; full text)
  - Found: "UCDP has a known tendency to be biased downward"; elicited under-reporting of about 100% for one-fatality events and about 30% at 100 fatalities; Syria 2020-22 under-reported by almost 60% (page as read). R package uncertainUCDP provides draws.
  - Bears on us: method to reuse: our dark-death shares (gapwatch conflict exposure, Sudan) could be reported with uncertainUCDP draws instead of best estimates only. It covers only documented events, not events never reported.
  - Label: confirmed

- **(Authors not shown on page as read) (2026). Assessing Reporting Delays in ACLED Conflict Event Data.** arXiv:2603.25964. https://arxiv.org/html/2603.25964v1 (opened 2026-12-17; full text, first ~100k characters)
  - Found: on ACLED Africa weekly releases (June 2024-June 2025), over half of events appear within two weeks; "events in more restrictive political and informational environments tend to be reported more slowly"; Sudan and Cameroon as cases.
  - Bears on us: context: reporting lag is itself a measurable "dark" layer, and it is worst in places our radar ledger also found dark (Sudan).
  - Label: confirmed

- **ACLED (2026, page as read). Frequently Asked Questions about myACLED.** https://acleddata.com/myacled-faqs (opened 2026-12-17; page via fetch tool; host blocked to curl here)
  - Found: "Open" tier gets aggregated data only; event-level data are lagged for "Research" tier; personal email domains default to Open. ACLED restricts "generating secondary products or effective substitutes".
  - Bears on us: context: explains why our tools use UCDP GED and GDELT, not ACLED event data; a public repo cannot redistribute ACLED-derived event tables.
  - Label: confirmed

### E. Syntheses on causality, and climate-extremism specifically

- **IPCC AR6 WGII (2022). Chapter 7: Health, Wellbeing and the Changing Structure of Communities.** https://www.ipcc.ch/report/ar6/wg2/chapter/chapter-7/ (opened 2026-12-17; full text, first ~100k characters)
  - Found: "Climate hazards have affected armed conflict within countries (medium confidence)," but "the influence of climate is small compared to socioeconomic, political and cultural factors (high confidence)."
  - Bears on us: context: our mostly-null climate_extremism results (four of five areas no link) sit comfortably inside this assessment.
  - Label: confirmed

- **von Uexkull, N., Buhaug, H. (2026). Climate change as a driver of armed conflict.** JRC Science for Policy Brief JRC145411 (ed. G. Schvitz). https://publications.jrc.ec.europa.eu/repository/bitstream/JRC145411/JRC145411_01.pdf (opened 2026-12-17; full text)
  - Found: "climate shocks, on their own, have limited influence on conflict risk in current societies"; effects are on dynamics of existing conflicts and local low-intensity violence more than onset; Syria's war more about state response than drought.
  - Bears on us: confirms: the "dynamics, not onset, local not national" framing suggests our tests should model monthly/seasonal event intensity in already-violent areas (which is what the Euphrates/Tigris test does) rather than onset.
  - Label: confirmed

- **Nett, K., Rüttinger, L. (2016). Insurgency, Terrorism and Organised Crime in a Warming Climate: Analysing the Links Between Climate Change and Non-State Armed Groups.** adelphi, Berlin. https://www.cbd.int/financial/doc/climate-insurgency.pdf (opened 2026-12-17; full text, first ~100k characters)
  - Found: case studies (Lake Chad/Boko Haram, Syria-Iraq/ISIS, Afghanistan/Taliban, Guatemala); climate as threat multiplier; ISIS dam control and the 2015 Ramadi dam closure as water weaponisation; evidence base partly news and secondary; "studies and papers specifically analysing the links between climate change and NSAGs are few and far between."
  - Bears on us: context: the qualitative source behind many "climate fuels extremism" claims; our climate_extremism repo is a quantitative check of exactly these cases, and finds the rainfall link only in Euphrates/Tigris and only in two of three products.
  - Label: confirmed

- **Romm, M. (2022). A Climate of Terror? Climate Change as an Indirect Contributor to Terrorism.** START Rapid Review #1, University of Maryland. https://www.start.umd.edu/sites/default/files/publications/local_attachments/Climate_Change_Terrorism_Rapid_Review_1_FINAL.pdf (opened 2026-12-17; full text)
  - Found: "the present evidence does not support a direct causal link between climate change and terrorist activity."; four indirect pathways; migration pathway weakest.
  - Bears on us: confirms our framing (indirect, data-dependent).
  - Label: confirmed

- **Koehnlein, B., Schon, J., Koren, O. (2024). Climate Harshness, Opportunity, and Environmental Violence.** International Interactions 50(5), 891-919. https://par.nsf.gov/servlets/purl/10596622 (opened 2026-12-17; full text)
  - Found: in Sahara transition zones (AfroGrid, 2003-2018; ACLED, UCDP GED, PITF; MODIS NDVI), attacks on civilians rise in months with higher NDVI, not scarcity; "climate-induced grievances do not noticeably drive violence against civilians" (truncated in fetch).
  - Bears on us: contradicts a scarcity-drives-violence reading and gives a testable opportunity hypothesis; NDVI CDR (reachable here) lets us test it with a vegetation record independent of the rainfall products.
  - Label: confirmed

- **Centre for Information Resilience (CIR) (2024). Effects of Climate Change on VEO Recruitment and Intercommunal Violence in West Africa.** https://www.info-res.org/app/uploads/2024/12/Effects-of-Climate-Change-on-VEO-recruitment-and-Intercommunal-Violence.pdf (opened 2026-12-17; full text)
  - Found: Liptako-Gourma (Mali, Niger, Burkina Faso); Trends.Earth land degradation, CHIRPS SPI-48, MODIS FIRMS fires, ACLED 2020-2023; declining land holds 27% of events (about three times average); precipitation shows little correlation with violence; "the significant increase in fires (+180%) from 2020-2023 is an effect of heightened violence". Not causal by its own statement.
  - Bears on us: confirms (rainfall weak) and connects to sudan_radar (fires as a trace of violence, not of climate). An OSINT group doing single-product analysis; our multi-product, pre-registered approach is distinct.
  - Label: confirmed

- **Foucher, V. (2023). "The Tale of a Disappearing Lake". The Boko Haram Insurgency and the Narrative Politics of the Climate Crisis.** Megatrends Afrika Spotlight 23 (SWP). https://www.megatrends-afrika.de/publikation/mta-spotlight-23-boko-haram-and-the-alleged-disappearance-of-lake-chad (opened 2026-12-17; full text)
  - Found: "The data are clear about Lake Chad: currently it is not drying up."; former fighters' accounts give climate a minor role; the climate story depoliticises the conflict.
  - Bears on us: re-opens Lake Chad (Pham-Duc et al. 2020 already cited) with the political-narrative critique; any Lake Chad direction must start from "lake is not shrinking".
  - Label: confirmed

- **Pacific Institute (2025). Water Conflict Chronology fact sheet (2025 update).** https://pacinst.org/wp-content/uploads/2025/11/Water-Conflict-Chronology_fact-sheet_2025_final.pdf (opened 2026-12-17; full text); methods page https://www.worldwater.org/definitions-methods-sources/ (opened via fetch tool; host blocked to curl)
  - Found: 420 water-related violent events in 2024 (355 in 2023), 24 coded as "weapon"; Western Asia 138 and sub-Saharan Africa 76 (page as read). Sources are "predominantly western, English-language"; locations sometimes centroids; ACLED, GTD, UCDP among nine inputs.
  - Bears on us: context + caution: the "surge" partly inherits the same reporting biases as ACLED/GDELT; it is not an independent count.
  - Label: confirmed

## Active now (2025-2026)

- **Precipitation network gaps as a headline problem.** Su et al. (Nature, April 2026) put network gaps at the centre of impact assessment; Jaime et al. (WCAS, Oct 2025) tie station outages to conflict; WMO's GBON/SOFF funding drives new African stations (Eos, Oct 2025). Distinct niche for us: nobody I found publishes an open, per-country, per-year count of gauge data actually reaching public archives (GHCN-Daily) in conflict countries, linked to how satellite products behave there. That is a ground-level twin of gapwatch.
- **New product versions.** CHIRPS3 (Scientific Data, April 2026) adds stations and an undercatch correction; validation papers on it are just appearing (Helmand 2026 used CHIRPS v3). Our CHIRPS result should be re-run on v3.
- **Product-choice sensitivity in applied economics.** Michler, Josephson and colleagues (2021-2024) are the active group; they work on agriculture, not conflict. A conflict-outcome version, pre-registered and multi-product, was not found in my search.
- **Conflict-data measurement fight.** ACLED (Raleigh et al. 2023) vs UCDP (Öberg 2025; Öberg & Yilmaz 2025) is live; UCDP is publishing uncertainty tools (Vesco et al. 2024, uncertainUCDP); a March 2026 preprint measures ACLED reporting lags. ACLED event data is tiered and lagged for researchers. Our niche: openly reproducible checks with UCDP + deduplicated GDELT only.
- **Climate-extremism evidence base still thin.** Recent work is qualitative or single-dataset (CIR 2024, ISS, TBI) or finds opportunity, not grievance (Koehnlein et al. 2024). JRC (2026) and IPCC keep "small influence" language. Room for a multi-product, pre-registered null-or-not ledger across the adelphi case regions.
- **Field data at Lake Chad.** A Rice University team (EurekAlert, 31 March 2026, https://www.eurekalert.org/news-releases/1122240, opened) is building ground datasets in north-east Nigeria; lead says "The idea that it is continuously vanishing is not supported by the data." No paper yet.
- **Compound hazards and displacement.** EGU 2026 abstract (Abdillahi et al., https://meetingorganizer.copernicus.org/EGU26/EGU26-23029.html, opened) attributes Somalia 2022-23 displacement to drought, flood, conflict and compound causes and calls to "harmonise trigger methodologies used across agencies and datasets".
- **West Africa household-level drought-conflict.** Sabella et al. (University of Florence WP 08/2026, https://www.disei.unifi.it/upload/sub/pubblicazioni/repec/pdf/wp08_2026.pdf, opened) use ERA5-based SPEI only with ACLED; no alternative precipitation product in the visible text. Typical of current work: one product, no cross-check.

## Where our results sit against this literature

- Known: rainfall products disagree enough to flip signs of weather-impact coefficients (Michler et al. 2021; Josephson et al. 2024) and to rival climate-model uncertainty in African hydrology (Tarek et al. 2021). Our Euphrates/Tigris dependence on the product is an instance of a known phenomenon.
- Likely new (not found in my search): a pre-registered climate-conflict test reported across three satellite rainfall records where the conclusion changes with the record. Nearest prior art is Khalifa & Henning (2020, working paper: civil-war result sensitive to GPCP vs World Bank rainfall). Dahm et al. (2023) flag indicator choice but do not re-run.
- Caution on our own reading: the product that drops our link (CMORPH-CDR) is rated least reliable in an arid basin (Qurishi et al. 2026) and absent from the top West African set (Houngnibo et al. 2023). So "CMORPH says no" is weaker evidence than "two products say yes" until checked against an independent referee. Unverified until done: which gauge analyses each CDR is bias-adjusted to (shared gauge inputs would make PERSIANN-CDR and CHIRPS agreement less independent).
- Known and quantified elsewhere only at continental scale: the gauge network is thin and shrinking in Africa (Su et al. 2026; IPCC Fig 9.15; Kidd et al. 2017). Conflict damaging stations is documented (Jaime et al. 2025, quantitative result not seen). Our GHCN-Daily "gauge days fall near zero after onset" result agrees in direction.
- Exploratory check run today (not a finding): counting GHCN-Daily rainfall stations whose first-last year span covers a year (inventory file, noaa-ghcn-pds, fetched 2026-12-17 21:02 UTC), Sudan falls 26 (2010) to 5 (2015) to 0 (2024); Mali 18 to 12; Iraq has 1 station in GHCN-Daily for the whole period; Somalia, South Sudan and Yemen 0; Germany 597 to 551. Spans overstate activity and the Sudan drop may be an archive-ingest change, so label likely at best until gauge-days are counted from the by-year files.
- Known: GDELT has geographic bias and duplication (Hammond & Weidmann 2014; Raleigh et al. 2023; Joshi et al. 2025), but Stundal et al. (2023) find machine- and human-geocoded data comparable in Colombia. A published GDELT-vs-UCDP comparison specific to the Sahel or Iraq in the 2020s was not found in my search (likely new).
- Our "UCDP events not worse-located in dry seasons" addresses location precision only; it says nothing about events never recorded. Vesco et al. (2024) estimate heavy under-reporting of small events; our dark-death shares should carry that uncertainty.
- Our climate_extremism null in four of five areas agrees with IPCC AR6 ("small compared to socioeconomic...") and JRC 2026; CIR (2024) also finds little precipitation-violence correlation in Liptako-Gourma. Koehnlein et al. (2024) suggest testing opportunity (greener months) rather than scarcity, which we have not done.
- Our VIIRS/MODIS fire results on burned villages sit beside CIR's claim that a +180% fire rise in Liptako-Gourma 2020-23 reflects violence; both say fire records trace violence more than climate. Ours is a validated detection rate against confirmed villages; theirs is a trend with no validation set.

## Candidate directions (new or deeper)

- **1. Product-swap ledger for climate-conflict ("how much does the answer depend on the rainfall record?").** Question: for a standard sub-national design (monthly growing-season rainfall anomaly vs UCDP GED events, admin-1 or 0.5° cells, fixed effects), in what share of conflict-affected countries do PERSIANN-CDR, CMORPH-CDR, CHIRPS (v2 and v3) and ERA5 give the same sign and significance? Why: turns our single Euphrates/Tigris observation into a general, citable measurement; directly answers Josephson et al.'s call for cross-product tests, in the conflict field. Data: PERSIANN-CDR (noaa-cdr-precip-persiann-pds, 200 at 2026-12-17T21:01Z), CMORPH-CDR (noaa-cdr-precip-cmorph-pds, 200 at 21:01Z), CHIRPS (data.chc.ucsb.edu, connection reset by server at 21:01Z; host allowed by proxy, so likely transient), ERA5 via Planetary Computer STAC (200 at 21:01Z; AWS era5-pds bucket 403), UCDP GED downloads (ucdp.uu.se/downloads 200 at 21:03Z; API 401, needs a token). Pre-registerable test: H1: in fewer than half of countries with ≥200 GED events 1998-2024 do all products agree on sign and 5% significance of the rainfall coefficient. Measure: per-country agreement indicator. Threshold: 50%. Negative control: repeat with temperature (ERA5 vs one other temperature record): expected high agreement, per Michler et al.; if temperature also disagrees, the design, not the rainfall record, is the problem. Placebo: shuffle years within country. Reuses: climate_extremism's shared rainfall loaders and pre-registration amendments machinery. Safety: aggregate, country/admin-1 only. Novelty: prior art for crops (Michler/Josephson) and one working-paper replication (Khalifa & Henning 2020); likely new for conflict at multi-country scale.

- **2. Gaugewatch: open ground-truth ledger per country per year.** Question: how many rain-gauge days per country per quarter reach GHCN-Daily, 1990-2025, and does the count fall after conflict onset relative to matched peaceful neighbours? Why: Su et al. (2026) and IPCC give continental declines; Jaime et al. (2025) show conflict effects without open per-country numbers. A gauge twin of gapwatch would show where every "station-blended" product (CHIRPS, gauge-adjusted CDRs) is in fact satellite-only. Data: GHCN-Daily by-year CSVs (noaa-ghcn-pds/csv/by_year/2024.csv, 200 at 2026-12-17T21:03Z; inventory downloaded 21:02Z), UCDP GED (above). Pre-registerable test: H1: countries with UCDP conflict onset (≥25 deaths/year after ≥3 quiet years) lose more PRCP gauge-days in the 3 years after onset than matched non-onset countries in the same region. Measure: log ratio of gauge-days, post 3 yrs vs pre 3 yrs. Threshold: difference-in-differences one-sided p<0.05 by permutation over matched pairs. Control: matched by region and pre-onset gauge count; second control: TMAX days (should fall in step if stations close, not if only rain gauges go). Reuses: gapwatch's per-country-per-quarter ledger structure and population/death overlays. Safety: publish country/quarter counts only; no station coordinates in outputs even though GHCN lists them. Novelty: prior art exists (Jaime et al. 2025, conflict within 5 km of stations); open, long-run, per-country version likely new.

- **3. NDVI as referee when rainfall products disagree.** Question: where PERSIANN-CDR and CHIRPS show a rainfall-fighting link and CMORPH-CDR does not (Euphrates/Tigris), which product's growing-season anomaly better predicts the following month's vegetation anomaly on rain-fed cropland and rangeland? Why: gauges are near zero there (RIMES/UNDP 2022; our GHCN check), so vegetation is the only open independent check; it also lets us test Koehnlein et al.'s opportunity hypothesis (violence in greener months). Data: NOAA NDVI CDR (noaa-cdr-ndvi-pds, 200 at 2026-12-17T21:01Z) plus the three rainfall CDRs. Pre-registerable test: H1: CMORPH-CDR's anomaly explains less NDVI anomaly variance (lagged 1-2 months, cropland-masked, wet season) than PERSIANN-CDR and CHIRPS. Measure: out-of-sample R² by product. Threshold: ≥0.05 R² gap, bootstrap 95% CI excluding 0. Control: a gauge-rich comparison region with the same climate (e.g. a non-conflict semi-arid region with GHCN coverage) where we can also score each product against gauges, to check that the NDVI referee agrees with gauges where both exist. Reuses: climate_extremism areas and products; planted_area's season-signal caution (NDVI follows season, so use anomalies, not levels). Safety: aggregate regions only. Novelty: NDVI-based cross-checks of rainfall products exist in remote sensing generally (not checked in this search); using it to adjudicate a climate-conflict disagreement is likely new.

- **4. GDELT vs UCDP in the Sahel and Iraq: duplication, centroid-snapping and missingness where the sky and ground are dark.** Question: per admin-1 per month 2015-2025 (Mali, Burkina Faso, Niger, Chad, Iraq, Sudan), how far do deduplicated GDELT violent-event counts track UCDP GED, what share of GDELT events are geocoded only to country or admin-1 centroids, and do those shares rise where our radar (gapwatch) or gauge ledger is dark? Why: Hammond & Weidmann (2014) and Raleigh et al. (2023) warn about GDELT; no 2020s comparison for these regions found; an "information darkness" index combining radar, gauge and press layers would be a distinct product. Data: GDELT 1.0/2.0 event files (data.gdeltproject.org, 200 at 2026-12-17T21:03Z), UCDP GED (above). Pre-registerable test: H1: GDELT's share of events geocoded at country/ADM1 precision is higher in UCDP-active admin-1 units that were radar-dark (gapwatch) than in radar-covered ones. Measure: centroid-precision share (GDELT geo type field). Threshold: ≥10 percentage point difference, permutation p<0.05. Control: same countries in quarters before Sentinel-1B failure (2019-2021). Dedup per Joshi et al. 2025 (URL- and actor-date clustering). Reuses: gapwatch quarterly masks; UCDP loaders. Safety: aggregate units only; no event-level maps of individuals. Novelty: comparison literature exists (Hammond & Weidmann 2014; Stundal et al. 2023 for ICEWS in Colombia); a Sahel/Iraq GDELT-UCDP-with-sensor-darkness study likely new.

- **5. Extremism-case ledger across the adelphi regions, with uncertainty on both sides.** Question: in the four adelphi case regions (Lake Chad basin, Euphrates/Tigris, Afghanistan, plus central Mali from our own set), is there any rainfall-violence or NDVI-violence association that holds across all rainfall products and across UCDP best/low/high (and uncertainUCDP draws)? Why: the climate-extremism claim rests largely on qualitative reports (Nett & Rüttinger 2016; CIR 2024); a single ledger showing "holds / depends on product / null" per region is a citable correction in either direction. Data: as in 1 and 3; Afghanistan adds a published validation (Qurishi et al. 2026) to calibrate expectations. Lake Chad must start from "lake not shrinking" (Foucher 2023; Pham-Duc et al. 2020). Pre-registerable test: per region, H1 (association) is declared only if all products agree in sign and 5% significance and the result holds in ≥90% of uncertainUCDP draws. Control: placebo years and placebo neighbouring regions without NSAG presence. Reuses: climate_extremism treated/control pairs. Safety: aggregate only; no localisation of groups. Novelty: syntheses exist (Romm 2022; Xie et al. 2024 not read in full); this multi-product, multi-uncertainty ledger is likely new.

## Seen, not read
- Scientific Reports (2022) monthly rainfall and conflict (CHIRPS only; body read but no title/authors on page) https://www.nature.com/articles/s41598-022-23079-y
- Precipitation trend uncertainty from product choice rivals or exceeds the magnitude of actual trends (Communications Earth & Environment, 2026) https://www.nature.com/articles/s43247-026-04148-w (fetch failed; host blocked to curl)
- King, M.D. (2015) The Weaponization of Water in Syria and Iraq, Washington Quarterly https://library.biiss.org/single/19549
- Daoudy, M. (2020) Water weaponization in the Syrian conflict https://eclass.duth.gr/modules/document/file.php/TMB336/2020%20Daoudy%20Marwa%20Water%20weaponization%20in%20the%20Syrian%20Conflict%20Strategies%20of%20Domination%20and%20Cooperation.pdf
- Ide, Brzoska, Donges, Schleussner (2020) Multi-method evidence for when and how climate-related disasters contribute to armed conflict risk https://ui.adsabs.harvard.edu/abs/2020GEC....6202063I
- Xie et al. (2024) The impacts of climate change on violent conflict risk: a review of causal pathways (abstract page only) https://eprints.lancs.ac.uk/id/eprint/225386
- McGuirk & Nunn, Transhumant Pastoralism, Climate Change and Conflict in Africa (fetch hit a browser check) https://nathannunn.sites.olt.ubc.ca/files/2024/03/McGuirk_Nunn_RESTUD_Manuscript.pdf
- Kushwaha et al. (2025) Common indicators hurt armed conflict prediction (read; climate plays smaller role than economics; CHIRPS only) https://arxiv.org/pdf/2503.00265
- Miguel & Satyanath (2011) Re-examining Economic Shocks and Civil Conflict (abstract read: rainfall-growth first stage weaker after 2000) https://econpapers.repec.org/RePEc:aea:aejapp:v:3:y:2011:i:4:p:228-32
- Jahn et al. (2025) GeoHealth, gridded precipitation for health in South America (read; ERA5 wet bias shifts vector-model inputs) https://eprints.whiterose.ac.uk/id/eprint/225357/8/GeoHealth%20-%202025%20-%20Jahn%20-%20Evaluation%20of%20the%20Performance%20and%20Utility%20of%20Global%20Gridded%20Precipitation%20Products%20for%20Health.pdf
- WMO (2023) Africa Increases Designation of GBON Stations (read; surface GBON stations designated 589 to 1,045 Jan-Jun 2023) https://wmo.int/media/magazine-article/africa-increases-designation-of-gbon-stations
- Radwan et al. (2025) Water 17(10) 1475, CHIRPS vs PERSIANN in the Middle East (read; numbers looked implausible, e.g. Saudi DJF mean 509 mm, so not used) https://www.mdpi.com/2073-4441/17/10/1475
- Tony Blair Institute, From crisis to conflict: climate change and violent extremism in the Sahel https://institute.global/insights/geopolitics-and-security/from-crisis-to-conflict-climate-change-and-violent-extremism-in-the-sahel
- Pacific Institute / New Security Beat interview on 2025 water-conflict surge https://www.newsecuritybeat.org/2025/12/water-conflicts-surge-globally-a-conversation-on-rising-threats/

## Reachability log
| UTC time | URL | result |
|---|---|---|
| 2026-12-17T21:01Z | https://noaa-cdr-precip-persiann-pds.s3.amazonaws.com/ | 200 |
| 2026-12-17T21:01Z | https://noaa-cdr-precip-cmorph-pds.s3.amazonaws.com/ | 200 |
| 2026-12-17T21:01Z | https://noaa-ghcn-pds.s3.amazonaws.com/ | 200 |
| 2026-12-17T21:01Z | https://noaa-cdr-ndvi-pds.s3.amazonaws.com/ | 200 |
| 2026-12-17T21:01Z | https://data.chc.ucsb.edu/products/CHIRPS-2.0/ | connection reset by peer (not a proxy 403; host on allow list; likely transient) |
| 2026-12-17T21:01Z | https://data.chc.ucsb.edu/products/CHIRPS/v3.0/ | connection reset by peer (same) |
| 2026-12-17T21:01Z | https://ucdpapi.pcr.uu.se/api/gedevents/25.1?pagesize=1 | 401 (reachable; API asks for a token) |
| 2026-12-17T21:03Z | https://ucdp.uu.se/downloads/ | 200 |
| 2026-12-17T21:01Z | http://data.gdeltproject.org/events/index.html | 301 (redirect to https) |
| 2026-12-17T21:03Z | https://data.gdeltproject.org/events/index.html | 200 |
| 2026-12-17T21:01Z | https://planetarycomputer.microsoft.com/api/stac/v1/collections/era5-pds | 200 |
| 2026-12-17T21:01Z | https://era5-pds.s3.amazonaws.com/ | 403 (S3 refuses listing; not proxy) |
| 2026-12-17T21:01Z | https://gpm1.gesdisc.eosdis.nasa.gov/data/GPM_L3/ (IMERG) | proxy 403, blocked |
| 2026-12-17T21:01Z | https://gws-access.jasmin.ac.uk/public/tamsat/ (TAMSAT) | proxy 403, blocked |
| 2026-12-17T21:01Z | https://opendata.dwd.de/climate_environment/GPCC/ | proxy 403, blocked |
| 2026-12-17T21:01Z | https://wdqms.wmo.int/ (WMO station-reporting monitor) | proxy 403, blocked |
| 2026-12-17T21:01Z | https://www.worldwater.org/water-conflict/ (Water Conflict Chronology) | proxy 403, blocked |
| 2026-12-17T21:01Z | https://acleddata.com/ | proxy 403, blocked |
| 2026-12-17T21:03Z | https://firms.modaps.eosdis.nasa.gov/ | proxy 403, blocked |
| 2026-12-17T21:03Z | https://noaa-ghcn-pds.s3.amazonaws.com/csv/by_year/2024.csv | 200 (HEAD) |
| 2026-12-17T21:02Z | https://noaa-ghcn-pds.s3.amazonaws.com/ghcnd-inventory.txt | 200, 36.4 MB downloaded |
| 2026-12-17T21:01Z | https://www.nature.com/articles/s43247-026-04148-w (paper page, curl) | proxy 403, blocked |
