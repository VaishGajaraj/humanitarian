# Famine and displacement early warning, and remote sensing of agriculture in conflict

Sudan is the central case.
All entries were opened on 2026-12-17 with WebFetch, a tool that summarises each page. Several pages
came back as stored copies, and the fetch note on each says when that copy was taken. Quotes are
verbatim from the fetched text as the tool returned it. Where only a landing page or abstract was
read, the entry says so.

## Reading list

### Famine classification (IPC / Famine Review Committee) and its data limits in Sudan

- **FAO / IPC Famine Review Committee (2025). Famine conditions confirmed in Sudan's El Fasher and Kadugli as hunger and malnutrition ease where conflict subsides.** FAO newsroom (press release on the IPC Sept 2025-May 2026 analysis, issued Nov 2025). https://www.fao.org/newsroom/detail/famine-conditions-confirmed-in-sudan-fasher-and-kadugli-as-hunger-and-malnutrition-ease-where-conflict-subsides/en (opened 2026-12-17; page)
  - Found: the FRC found "famine conditions (IPC Phase 5 – with reasonable evidence) are occurring in El Fasher in North Darfur and Kadugli in South Kordofan". It projected a risk of famine in 20 more areas of Greater Darfur and Kordofan. Dilling could not be classified because of "insufficient reliable data", which the release puts down to restricted access and ongoing fighting. It puts 21.2 million people in IPC3+ (45%).
  - Bears on us: context and a gap. The classification is data-limited exactly where our gapwatch and conflict-exposure results show free radar was dark through early 2025 (Darfur, Kordofan). The release mentions no satellite evidence.
  - Label: confirmed

- **IPC (2026). Sudan: Acute Food Insecurity Special Snapshot, Feb 2026 - Jan 2027 (published 14 May 2026).** IPC via Food Security Portal. https://www.foodsecurityportal.org/sites/default/files/2026-05/IPC_Sudan_Acute_Food_Insecurity_Feb2026_Jan2027_Special_Snapshot.pdf (opened 2026-12-17; full text as summarised)
  - Found: analysis was "conducted remotely" (25 Mar-10 Apr 2026). About 19.5 million people are in IPC3+ and about 135,000 in Phase 5. No area is currently classified Famine. 14 areas are at risk of famine under a reasonable worst case for June-Sept 2026, 7 of them new. Projections cover only 56 of 195 localities and IDP settlements, and 24 of the 56 "were inferred from similar nearby areas". Evidence level is Medium. North Kordofan and parts of Blue Nile were not analysed, and Um Baru, Kernoi and At Tina are "likely underreported". The snapshot does not mention remote sensing.
  - Bears on us: opens a gap. The IPC already uses spatial inference (neighbour areas) in place of outcome data. That is a measurable property: which classified areas rested on inference, and did free sensors see those areas? It is the gapwatch idea applied to the evidence base of famine classification.
  - Label: confirmed (numbers as read from the PDF summary)

### FEWS NET accuracy and the 2025-26 interruption

- **Bertetti, Agnolucci, Calzadilla & Capra (2024). An independent evaluation of the Famine Early Warning Systems Network food security projections.** arXiv 2410.09384 (the fetched page names *Global Food Security* as the venue). https://arxiv.org/html/2410.09384v1 (opened 2026-12-17; full text as summarised)
  - Found: near-term (ML1) projections vs next-period current status, 24 African countries plus Yemen, from 2016. "FEWSNET's predictive accuracy is high, with an average accuracy of around 78%". Of the misses, 98.7% were within one IPC class. Somalia scored worst (57%), then South Sudan (60%). "most of the consistently low prediction accuracy can be attributed to the occurrence of conflicts". A carryover rule (last period's class) scored about 76%. The paper prints this as "0.76%", almost certainly a typo. The other two simple rules scored about 74% and 67%. All areas are weighted equally, regardless of population.
  - Bears on us: confirms a pattern we keep finding, that a naive rule nearly matches the instrument. A persistence rule is within about 2 points of FEWS NET, just as our year-only rule matched the VH cropland signal (planted_area). Conflict is where it fails.
  - Label: likely (the 76% persistence figure rests on reading a typo; the 78% headline is confirmed)

- **Backer & Billing (2021). Visualizing trends in food security across Africa, 2009-2020: Data and animations at a grid-cell level.** *Data in Brief* 36, 106999. https://pmc.ncbi.nlm.nih.gov/articles/PMC8056404 (opened 2026-12-17; full text)
  - Found: a grid-cell dataset of FEWS NET classifications for 25 countries (including Sudan and Yemen), July 2009 to Oct 2020, released to support the companion accuracy paper (Backer & Billing, *Global Food Security* 2021, not opened). It defines bias as current assessment minus prior projection: "Positive values of bias imply under-projection". It reports no accuracy results itself.
  - Bears on us: method to reuse. A grid-cell FEWS NET panel can be joined to our per-cell radar/optical coverage ledger to ask whether projection bias is larger where sensors were dark.
  - Label: confirmed

- **GPB / NPR (31 Aug 2026). Whatever happened to the U.S. famine alert system that Trump shut down, then reopened.** GPB News (NPR story). https://www.gpb.org/news/2026/08/31/whatever-happened-the-us-famine-alert-system-trump-shut-down-then-reopened (opened 2026-12-17; page)
  - Found: FEWS NET was suspended for about six months in early 2025 in the foreign-aid freeze, then "did eventually come back online". In Aug 2026, Somalia, Afghanistan and Yemen were dropped from the Peak Food Assistance Needs brief, and Somalia's map was a gray outline after July. The State Department said reporting on the three "will resume ... in September". The page gives no restoration date and no current status for Sudan.
  - Bears on us: context and a direction. The early-warning system itself has coverage gaps over time, which could be logged the same way gapwatch logs radar.
  - Label: confirmed (as reported by NPR; exact dates unverified)

### ML nowcasting of food insecurity, and its critiques

- **Martini, Bracci, Riches, Jaiswal, Corea, Rivers, Husain & Omodei (2022). Machine learning can guide food security efforts when primary data are not available.** *Nature Food* 3(9), 716-728. https://link.springer.com/10.1038/s43016-022-00587-8 (opened 2026-12-17; full text as summarised; authors confirmed at https://research.ceu.edu/en/publications/machine-learning-can-guide-food-security-efforts-when-primary-dat/)
  - Found: these are the WFP models behind near-real-time food consumption estimates (XGBoost; 78 countries). Test R² is 0.81 with the prior assessment as an input, 0.74 with secondary data only, and 0.51 for a naive prior-only baseline. Only 44.2% of food-consumption nowcasts landed within ±5 points of the observed value. The authors say predictions should trigger rapid assessments, not drive decisions, and that "explaining individual predictions is different from understanding driving factors".
  - Bears on us: context and a method. The model has a persistence baseline and an honest in-band rate, which is a standard our planted_area tests already follow.
  - Label: confirmed

- **Machefer, Ronco et al. (likely 2026). Predicting acute food crises and discovering actionable drivers with causal machine learning.** arXiv 2611.34629 (JRC, IPC GSU, OCHA, World Bank co-authors). https://arxiv.org/pdf/2611.34629 (opened 2026-12-17; full text as summarised)
  - Found: Admin-2 monthly forecasts across 80 countries (2007-2024). Pooled PR-AUC is about 0.88, but Nigeria reaches only 0.429. "Emergency occurrence and crisis escalation remain difficult to model reliably due to severe class imbalance". Gap-filling was done on the full dataset, a leakage risk the authors acknowledge. Causal estimates are "structurally modest".
  - Bears on us: context. This is active work (2026), and it still struggles with Phase 4+ escalation, the part that matters for famine. Its inputs include agroclimate layers. It does not audit whether those layers saw conflict areas, which is our niche.
  - Label: likely (date not stated on the page)

- **(Authors not listed on the page read) (2025). Potential and limitations of machine learning modeling for forecasting Acute Food Insecurity.** Elsevier, via the EU Knowledge for Policy listing. https://knowledge-for-policy.ec.europa.eu/publication/potential-limitations-machine-learning-modeling-forecasting-acute-food-insecurity_en (opened 2026-12-17; listing/abstract only)
  - Found: "Target variables for AFI ML modeling are scattered and have uneven coverage across sources"; past food insecurity is a major driver of predictions.
  - Bears on us: context. Label quality and persistence are the known weak points.
  - Label: likely (abstract-level only)

### Crop monitoring in conflict: how studies validate, and whether they face our seasonal confound

- **Chausse, Andersen, Howarth, Mooney, Poole, Raymond, Kerner, Tárano & Becker-Reshef (2026). The Impact of Systematic Razing of Agricultural Communities around El-Fasher: A Remote Sensing Study.** Yale Humanitarian Research Lab with NASA Harvest, 10 March 2026. https://ysph.yale.edu/download-file/f2198498-1b4e-4e83-8abb-56055b36b73e/ (opened 2026-12-17; full text as summarised by WebFetch; curl download was refused by this machine's proxy). News page: https://ysph.yale.edu/hrl/news-article/hrl-report-rsf-intentionally-targeted-agricultural-communities-el-fasher/ (opened 2026-12-17)
  - Found: these are the same 41 communities that our sudan_radar used as the confirmed set. The crop class (Dynamic World, Aug-Sep mode composite, 2 km buffers) fell from 7.16 km² average baseline (2019-23) to 1.25 km² in 2024, about 82%. There is no non-razed control group. The report's own caveats: "Dynamic World does not use temporal information for classification" and "The Dynamic World classifier can be error prone regarding climate in North Darfur". 2024 rainfall was 33.7% above 2023, with flooding and "likely planting delays". The body text says rainfall likely contributed, but Appendix B says it was "not a contributing factor". The distance-to-crop ratio is printed inconsistently (4.6x vs about 5.6x).
  - Bears on us: opens a gap, and a direct test. This is the most important item here. A published crop-loss claim on our exact villages rests on a single-date classifier that Kerner et al. (below) rank among the weakest in Sub-Saharan Africa, in an abnormally wet year, with no control villages. Our planted_area result (the season dominates the signal) says that is exactly the confound to test. We do not claim their result is wrong. Razing plus depopulation makes a large drop plausible, and VHR visual checks found reduced or no activity at 33 of 41 sites. The point is that the satellite area number is not yet separated from season.
  - Label: confirmed (content of the report); the gap is our reading

- **Kerner, Nakalembe, Yeh, Zvonkov, Skakun, Becker-Reshef & McNally (2024). Satellite Data Shows Resilience of Tigrayan Farmers in Crop Cultivation During Civil War.** arXiv 2312.10819v2 (the page lists *Science of Remote Sensing*). https://arxiv.org/html/2312.10819v2 (opened 2026-12-17; full text as summarised, last 20k characters not read)
  - Found: an LSTM cropland classifier on Sentinel-2, Sentinel-1 and DEM inputs for 2020 and 2021. Area is estimated from a stratified reference sample of 799 points (Olofsson good practice), not by pixel counting. Test F1 is 0.69 for 2020 and 0.78 for 2021. A field survey of 161 fields from Ghent and Mekelle universities was used to tune post-processing. Cultivated area is 1,132 ± 133 kha (2020) vs 1,217 ± 132 kha (2021), with no significant loss. They concede that fallow and cultivated fields look alike, and that "differences in rainfall between the two years could affect vegetation patterns".
  - Bears on us: method to reuse, and partial confirmation. This is the strongest validation design found: a sample-based area estimate with confidence intervals plus field data. It names the rainfall confound but does not run a placebo-year test.
  - Label: confirmed

- **Kussul, Shelestov, Yailymov, Yailimova, Lemoine & Deininger (2025). Assessment of war-induced agricultural land use changes in Ukraine using machine learning applied to Sentinel satellite data.** *Int. J. Applied Earth Observation and Geoinformation*, 10.1016/j.jag.2025.104551. https://publications.jrc.ec.europa.eu/repository/handle/JRC145043 (opened 2026-12-17; abstract)
  - Found: Random Forest/MLP on Sentinel-1 and Sentinel-2 for 2016-2024, with transfer learning for conflict areas where ground truth is scarce. F1 is above 90% for most of 14 crop classes plus abandoned land. Arable land shrank about 10% nationwide.
  - Bears on us: context. Ukraine has rich in-situ labels and Sudan does not, so this level of accuracy is not transferable.
  - Label: confirmed (abstract)

- **Dai, Cheng, Kan, Li, Liu & Wu (2024). Impact of Arable Land Abandonment on Crop Production Losses in Ukraine During the Armed Conflict.** *Remote Sensing* 16, 4207. https://mdpi-res.com/d_attachment/remotesensing/remotesensing-16-04207/article_deploy/remotesensing-16-04207.pdf (opened 2026-12-17; full text as summarised)
  - Found: max-NDVI drop (2022 vs 2019-21) with Otsu thresholds gives 2.34-2.40 Mha abandoned (about 7.1-7.3%). No reference samples or accuracy metrics are reported, and they cite "the difficulty of obtaining validation samples". 2022 weather is mentioned only to explain small losses ("meteorological conditions in 2022 were favorable"), not tested as a confounder.
  - Bears on us: confirms the gap. A common design (a drop vs a multi-year baseline) has no weather or placebo control.
  - Label: confirmed

- **Eklund, Theisen, Baumann, Tollefsen, Kuemmerle & Nielsen (2022). Societal drought vulnerability and the Syrian climate-conflict nexus are better explained by agriculture than meteorology.** *Communications Earth & Environment* 3, 85. https://link.springer.com/article/10.1038/s43247-022-00405-w (opened 2026-12-17; full text as summarised)
  - Found: annual MODIS cropland and fallow maps for 2000-2016, validated yearly (about 90% overall accuracy, with CIs). Fallow spiked from about 16% (2007) to about 50% (2008) and recovered, and only about 0.5% was long-term abandonment. Drought (SPEI-6) is modelled explicitly. The post-2008 sensitivity "can only to a small extent be safely attributed to violence proximate to croplands".
  - Bears on us: method to reuse, and it confirms our caution. This is the one study found that models meteorology alongside conflict and finds conflict attribution weak, in line with our climate_extremism finding that the rainfall-fighting link depends on the record used.
  - Label: confirmed

- **Sidahmed & Mohamed (2025). Impact of Armed Conflict on Crop Production in Greater Khartoum, Sudan.** IFPRI Sudan Strategy Support Program Working Paper 23. https://cgspace.cgiar.org/server/api/core/bitstreams/44dce31a-9576-4b51-a01b-cc41abc83762/content (opened 2026-12-17; full text as summarised)
  - Found: Sentinel-2 NDVI for December 2022 vs December 2024, plus manual interpretation and a phone survey (397 respondents). Cultivated area fell 21.8% and centre-pivot fields 86.7%. "ground-truthing of the satellite imagery that was used in the analysis was minimal". Same-season comparison, no rainfall control (an irrigated area). The text is internally inconsistent: 36% vs 15% of farmers not cultivating.
  - Bears on us: confirms a pattern. Sudan conflict-crop evidence rests on two-date NDVI with minimal validation. Because this is mostly irrigated land, the rainfall confound is smaller here than in Darfur.
  - Label: confirmed

- **Li, Li, Sticher, Bara, Zeng et al. (2026). Crop production rebound masks persistent war impacts in Sudan.** Research Square preprint rs-11554497/v1, posted 2026-12-04, not peer reviewed. https://www.researchsquare.com/article/rs-11554497/v1 (opened 2026-12-17; abstract)
  - Found: using "satellite-derived 30 m cropland maps", production "rebounded above pre-war levels (+10%) in the second year", roughly half from easing conflict and partly from improved climate. Conflict suppression fell from 36% to 24%. Losses deepened in the smallholder west, while parts of the mechanised centre-east "turned to gains".
  - Bears on us: active now (two weeks old). Its attribution splits climate from conflict, so it is the study to hold against our seasonal-confound test once the full text is out. Its west-vs-east split is the same Darfur question as our planted_area work.
  - Label: likely (abstract only; method and validation unseen)

- **FAO (2025). A Remote Sensing Assessment of Cultivated Cropland Area in the Sudan during the Summer Season.** FAO technical report (page dated 30/06/2025). https://www.fao.org/platforms/water-scarcity/Knowledge/knowledge-products/detail/a-remote-sensing-assessment-of-cultivated-cropland-area-in-the-sudan-during-the-summer-season/en (opened 2026-12-17; landing page)
  - Found: summer 2023 cultivated area was 15,359,053 ha, a 14.6% decline vs 2018-22. Summer 2024 was 19,148,190 ha (+6.4%), "a significant recovery". Sensors and validation are not described on the page, and it notes "limited availability of updated agricultural data".
  - Bears on us: an input for a disagreement audit. See the CFSAM entry below.
  - Label: confirmed (numbers as read from the page)

- **FAO (2024). Special Report: 2023 FAO Crop and Food Supply Assessment Mission (CFSAM) to the Republic of the Sudan (19 March 2024).** https://www.fao.org/3/cd0053EN/cd0053en.pdf (opened 2026-12-17; full text as summarised, last 20k characters not read)
  - Found: 2023 sorghum planted area is about 9.8 Mha, roughly 1% above the previous year and the five-year average, but only 61% was harvested. Millet planted area is about 3.9 Mha, 20% below the previous year. Areas came mainly from state authorities' official figures, and "field visits were conducted to cross check official estimates" where security allowed. Satellite data was used for rainfall and vegetation conditions, not area.
  - Bears on us: opens a gap. In the same season, FAO's own remote-sensing report says cultivated area fell 14.6%, while the CFSAM's official planted sorghum is flat. These are different quantities (all crops vs one crop; cultivated vs planted), so this is not a proven contradiction. But no published reconciliation was found. This extends our planted_area finding (FAO mission reports disagree by up to a third on Darfur 2019/20).
  - Label: confirmed (both figures as read); the disagreement framing is ours

- **Mercy Corps Global Crisis Analysis (2024). Sudan Crisis Analysis: Remote Sensing to Anticipate Agriculture Conditions: Gedaref State (March 2024).** https://www.prosperglobal.org/sites/default/files/2024-03/sudan-gedaref-remote-sensing-march-2024.pdf (opened 2026-12-17 via redirect from mercycorps.org; full text as summarised)
  - Found: an ML model of NDVI from soil moisture and precipitation, projected to July 2024. NDVI is "an imperfect proxy for agricultural productivity" and "does not distinguish between crops and weeds". No fieldwork was possible.
  - Bears on us: confirms that the NDVI crop/weed confusion is acknowledged in NGO practice.
  - Label: confirmed

- **Al Jazeera staff (4 May 2026). Satellite imagery reveals how Sudan's war scorched its 'breadbasket'.** Al Jazeera digital investigation. https://www.aljazeera.com/economy/2026/5/4/satellite-imagery-reveals-how-sudans-war-scorched-its-breadbasket (opened 2026-12-17; page)
  - Found: Sentinel-2 NDVI over the Gezira, Rahad and Suki schemes, with Khartoum used as a control because it shares climate and rainfall. NDVI "cannot inherently differentiate between crops and wild grass that often reclaims abandoned fields". December 2025 shows "a notable improvement in crop health" in Gezira.
  - Bears on us: method to reuse (a climate-matched control area) and context for OSINT newsroom practice. Note that Khartoum is itself conflict-affected, so it is a weak control.
  - Label: confirmed

- **Darbyshire, E. (2020). Yemen's agriculture in distress: A case study of wadis Zabid and Rima, the Tihamah.** Conflict and Environment Observatory (CEOBS). https://ceobs.org/how-has-the-conflict-impacted-agriculture-in-the-tihamah (opened 2026-12-17; page)
  - Found: FAO WaPOR biomass (2009-13 vs 2014-19), with about 46% of cropland "in distress". The author attributes this mainly to diesel access for pumping, not strikes. ACLED incident timing does not match the biomass losses. Rainfall, flood and groundwater are checked: "no evidence of damaging flooding can be seen". Yemeni gauge data stopped after the war began.
  - Bears on us: method to reuse. It is an explicit check of alternative drivers, and gauge loss in war matches our climate_extremism GHCN finding.
  - Label: confirmed

- **Ahmed, Rotich, Kipkulei, Lameck, Gallai & Czimber (2025). Vegetation Dynamics and Climate Variability in Conflict Zones: A Case Study of Sortony Internally Displaced Camp, Darfur, Sudan.** *Land* 14(8), 1680. https://www.mdpi.com/2073-445X/14/8/1680 (opened 2026-12-17; full text as summarised)
  - Found: October Sentinel-2/PlanetScope NDVI for 2015-2024 around an IDP camp. SPEI shows a dry period 2000-2014 and "wetter conditions from 2015 to 2024". There was no ground truth, so attributing change to displacement is inferential.
  - Bears on us: confirms that greening in Darfur over our study window is at least partly a rainfall regime shift. Any "crop loss" or "recovery" in Darfur must be separated from that shift.
  - Label: confirmed

### Cropland masks in semi-arid Africa and their disagreement

- **Kerner, Nakalembe, Yang, Zvonkov, McWeeny, Tseng & Becker-Reshef (2023/2024). How accurate are existing land cover maps for agriculture in Sub-Saharan Africa?** arXiv 2307.02575v2 (June 2024). https://arxiv.org/html/2307.02575v2 (opened 2026-12-17; full text as summarised)
  - Found: 11 maps compared in 8 countries, among them Digital Earth Africa, Dynamic World, Esri, WorldCover and GLAD. Mean F1 ranges from 0.21 in Mali to 0.71 in Rwanda. Mali precision is 0.15. Dynamic World is among the lowest performers. "very low consensus across the 11 compared maps", with all maps agreeing on cropland in under 0.5% of pixels.
  - Bears on us: confirms and opens a gap. The Sahel (Mali) is the worst case, and Sudan is not in the study. Our planted_area results and any Darfur crop-area claim (including HRL's) inherit this uncertainty.
  - Label: confirmed

- **Van Tricht, Degerickx, Gilliams et al. (2023). WorldCereal: a dynamic open-source system for global-scale, seasonal, and reproducible crop and irrigation mapping.** *Earth System Science Data* 15, 5491-5515. https://essd.copernicus.org/articles/15/5491/2023/ (opened 2026-12-17; full text as summarised)
  - Found: global temporary-crop user's accuracy is 88.5% and producer's 92.1%, but "Africa has the lowest accuracy numbers". The authors attribute this to "agricultural landscape complexity in combination with large training data gaps".
  - Bears on us: context. WorldCereal is a candidate mask, but its RDM/terrascope hosts are blocked here (see the log).
  - Label: confirmed

### Displacement estimation from open data

- **IOM DTM Sudan (2024). About DTM Sudan: Active Methodological Components 2024.** ReliefWeb. https://reliefweb.int/report/sudan/about-dtm-sudan-active-methodological-components-2024 (opened 2026-12-17; page)
  - Found: DTM data "represents the official source for IDP figures in Sudan" and feeds the HNO, the HRP and IDMC's GRID. Collection has been continuous since 15 April 2023. The page gives no estimation method or error statement.
  - Bears on us: opens a gap. The official displacement count has no public error model on its summary page. Any open-data cross-check (night lights, camp footprint growth) would be an independent second look.
  - Label: confirmed

- **IDMC (2025). Sustaining an essential dataset: The global baseline on internal displacement.** https://api.internal-displacement.org/sites/default/files/publications/documents/IDMC%202025%20Sustaining%20an%20essential%20dataset%20global%20baseline.pdf (opened 2026-12-17; full text as summarised)
  - Found: "drastic funding cuts" threaten the dataset. IOM DTM produces about half of global conflict-displacement figures. Data carry caveats from "lack of access to certain areas". Some conflict figures were overestimates, and some caseloads were removed for lack of verification.
  - Bears on us: context. The displacement baseline is losing funding just as FEWS NET was interrupted, so open, independent checks gain value.
  - Label: confirmed

- **Iradukunda, Rowe & Pietrostefani (likely 2025). Producing population-level estimates of internal displacement in Ukraine using GPS mobile phone data.** arXiv 2504.00003v1. https://arxiv.org/html/2504.00003v1 (opened 2026-12-17; full text as summarised)
  - Found: about 25 million app devices, scaled to WorldPop and UNHCR. Estimates are compared with IOM surveys and Facebook-based estimates by correlation only. "validating the resulting spatially granular estimates remains a significant challenge". The raw data cannot be shared.
  - Bears on us: context. Phone-based displacement methods depend on proprietary data and network coverage, which Sudan lacks (power and telecom outages), so they are not reproducible from open data.
  - Label: likely (date inferred from the arXiv ID)

- **Zhizhin, Ziv, Elvidge & Bazilian (19 May 2024). Satellite Data Captures Power Outages in Sudan's Civil War.** Payne Institute, Colorado School of Mines. https://payneinstitute.mines.edu/satellite-data-captures-power-outages-in-sudans-civil-war/ (opened 2026-12-17; page)
  - Found: VIIRS DNB nightly lights over Khartoum in May 2023 "dimmed to the noise level", and countrywide dimming lagged the war's start by 2-3 weeks. The authors do not link this to displacement numbers or test other causes.
  - Bears on us: method to reuse, and a caution. In Sudan, night lights measure grid failure before they measure people, so lights alone cannot count displacement.
  - Label: confirmed

## Where our results sit against this literature

- **The seasonal confound is named but not tested.** Kerner et al. (Tigray) say rainfall differences "could affect vegetation patterns". The HRL/NASA Harvest El-Fasher report concedes flooding and planting delays in a 33.7%-wetter 2024. Dai et al. (Ukraine) treat weather only as an explanation for yields. Ahmed et al. show Darfur turning wetter from 2015. None of the conflict-crop studies found runs a placebo-year or control-area test of the kind our planted_area work did, where a year-only rule matched the satellite signal. Eklund et al. (Syria) is the exception, since it models drought explicitly. Likely new: a pre-registered season placebo applied to published conflict-crop claims, not found in my search.
- **A published crop-loss number on our exact village set.** HRL/NASA Harvest (March 2026) report an 82% fall in Dynamic World crop area within 2 km of the same 41 North Darfur communities our sudan_radar used. Our radar result there was negative (AUC 0.21). Their optical crop result is positive, but it uses a map class that Kerner et al. rate among the weakest in Sub-Saharan Africa, it has no non-razed controls, and it covers an abnormally wet year. Running the two side by side on the same villages, with matched controls, is the direct next step. We do not dispute that razing and depopulation happened.
- **A naive rule nearly matches the instrument.** FEWS NET at about 78% accuracy vs carryover at about 76% (Bertetti et al.), WFP's model with R² 0.74 vs a naive 0.51 (Martini et al.), and our year-only rule matching the VH signal all point the same way: honest baselines show how little the added signal contributes, especially in conflict. This is already known for FEWS NET. For crop signals in Sudan it is likely new: not found in my search.
- **Disagreement among official area estimates.** For summer 2023, FAO's remote-sensing assessment gives cultivated area -14.6% vs 2018-22, while the CFSAM (state authority figures) gives planted sorghum about +1% vs average and millet -20% vs the prior year. The Li et al. preprint (Dec 2026) gives production +10% above pre-war by year two. I found no published audit that reconciles FAO RS, CFSAM, USDA FAS and GEOGLAM area figures for Sudan. Likely new: not found in my search. (USDA FAS and GEOGLAM figures could not be fetched; their hosts are blocked here.)
- **Validation practice in the field is weak in Sudan specifically.** The IFPRI Khartoum paper says ground truthing "was minimal". The HRL report gives no accuracy metrics for its crop class. The FAO RS landing page describes no validation. NGO analyses (Mercy Corps) and newsroom work (Al Jazeera) note NDVI's crop/weed confusion. By contrast, Tigray (Kerner) and Ukraine (Kussul) use sample-based area estimates or F1 against field labels. Our insistence on pre-registered tests against confirmed events fits that stronger end.
- **Famine classification is data-limited where our sensors were dark.** The IPC's 2026 snapshot inferred 24 of 56 projected areas from neighbours, could not analyse North Kordofan, and the FRC could not classify Dilling. Our gapwatch shows Sudan, and Darfur and Kordofan in particular, radar-dark 2022Q1-2025Q1, the period of the first famine classifications. The two gaps (outcome data and free imagery) coincide in space. That overlap has not been measured. Likely new: not found in my search.
- **Early warning has its own coverage gaps.** FEWS NET was offline about six months in 2025 and dropped Somalia, Afghanistan and Yemen from a brief in Aug 2026, while IDMC reports funding cuts to the displacement baseline. This parallels our access_ledger finding that free archives held up when commercial access was cut. A dated ledger of when each early-warning product went quiet, per country, would be a natural extension.
- **Night lights in Sudan track power, not people** (Payne Institute). This matches our general finding that a free signal often measures something other than what is assumed, so it is not new, but it bounds any displacement direction we take.
- **Cropland mask disagreement is worst in the Sahel** (Mali F1 0.21; all maps agree on under 0.5% of pixels). Sudan was not studied. A Sudan replication is cheap with reachable data (Planetary Computer WorldCover and io-lulc, Digital Earth Africa crop_mask_sahel and crop_mask_northern).

## Active now (2025-2026)

- **NASA Harvest + Yale HRL** (March 2026): remote sensing of a starvation campaign around El Fasher. They are building this line of work, and Danielle Poole calls it "the first of its kind". Our distinct contribution: an independent, pre-registered control-village and season-placebo test of the same claim with fully open data. That makes us a replicator and auditor, not a competitor.
- **Li, Sticher, Bara et al.** (Research Square, 4 Dec 2026): war vs climate attribution of Sudan crop production with 30 m maps. It is under review now. Our niche is to check whether its climate split survives a different rainfall record, as in our climate_extremism finding that results depend on PERSIANN vs CHIRPS vs CMORPH.
- **JRC / IPC GSU / World Bank causal-ML food crisis forecasting** (Machefer, Ronco et al., 2026), and the 2025 review of ML limits for acute food insecurity. Our niche: an audit of inputs. Were the agroclimate predictors actually observed in the conflict cells, or gap-filled?
- **IPC Sudan cycle**: the Feb 2026 Alert and the May 2026 Special Snapshot (14 areas at risk of famine, 24 areas inferred). The next full analysis should follow. Our niche: an evidence-coverage overlay per classified area.
- **FEWS NET under State Department management** (after the 2025 suspension; country drops in Aug 2026). Our niche: a public outage ledger.
- **Newsroom OSINT on Sudan agriculture and camps**: Al Jazeera's Gezira NDVI investigation (May 2026) and Sanad camp-area measurements (Dec 2025); World Vision's "Hollowed Earth" (July 2026, about 40,000 km² claimed, method not shown). Our niche: reproducible open code with stated error rates, which these lack.
- **WorldCereal and Digital Earth Africa crop masks** are being updated. Our niche: Sudan-specific agreement statistics, which Kerner et al. did not cover.

## Candidate directions (new or deeper)

- **1. Control-village and season-placebo test of the El-Fasher crop-loss claim.**
  Question: does the reported about 82% crop-area fall around the 41 razed communities exceed what matched non-razed villages show in the same 2024 season, and what the same method shows in placebo years? Why it matters: it is the main published remote-sensing evidence for an alleged starvation campaign, and our planted_area work shows season can drive these signals. Data: Sentinel-2 L2A on Planetary Computer, https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-2-l2a (200 at 21:00:19 UTC); Esri io-lulc annual, https://planetarycomputer.microsoft.com/api/stac/v1/collections/io-lulc-annual-v02 (200 at 21:00:07); ESA WorldCover (200 at 21:00:07); Digital Earth Africa crop mask, https://deafrica-services.s3.af-south-1.amazonaws.com/ (200 at 21:00:08; crop_mask_sahel/ and crop_mask_northern/ prefixes listed at 21:00:20); CHIRPS, https://data.chc.ucsb.edu/products/CHIRPS-2.0/ (host reached, 404 on that path at 21:00:12, so check the exact path). Dynamic World itself is only on Earth Engine, which needs an account and is not usable here. Use Sentinel-2 crop proxies plus io-lulc and WorldCover instead, and say so. Pre-registerable test: H1, razed-village 2 km crop proxy (peak-season NDVI amplitude within a fixed mask) falls more in 2024 vs 2019-23 than matched control villages (matched on baseline crop proxy, rainfall zone and distance to El Fasher, taken from settlements outside the HRL list and outside the conflict events used to confirm). Measure: difference-in-differences with block bootstrap CI. Threshold: CI excludes 0 and the effect is at least 2x the largest placebo-year effect (2020, 2021, 2022 each treated as fake "attack years"). Control: the placebo years, plus a rainfall covariate. Reuses: sudan_radar village loader (footprints stay git-ignored), planted_area season-variation code, the conflict_exposure block-resampling helper. Safety: the communities are already public in HRL's report; publish aggregates only, no coordinates; no targeting value. Novelty: likely new, since HRL ran no controls; prior art for the design is Eklund et al. (meteorology modelled) and the Al Jazeera climate-matched control.

- **2. Sudan cropland-mask agreement atlas (a Sudan replication of Kerner et al.).**
  Question: how far do WorldCover, Esri io-lulc and Digital Earth Africa crop masks agree on cropland in Sudan's rainfed belt, by state, and does agreement collapse in Darfur and Kordofan as it did in Mali? Why it matters: every area number (FAO RS, HRL, Li et al., our planted_area) depends on a mask choice. Data: Planetary Computer esa-worldcover and io-lulc-annual-v02 (200, 21:00:07 UTC); DE Africa crop_mask_* (200, 21:00:08). WorldCereal hosts are blocked (ewoc-rdm-api.iiasa.ac.at and services.terrascope.be, proxy 403 at 21:00:08). Pre-registerable test: H1, the Darfur+Kordofan unanimous-agreement share is below half the Gezira/Gedaref share. Measure: unanimous and pairwise agreement (Jaccard) per state, plus area spread (max/min). Threshold: pre-set at 0.5x. Control: irrigated Gezira as a high-agreement reference. Reuses: gapwatch per-country/per-cell tiling and ledger format. Safety: land cover only, aggregate. Novelty: Kerner et al. did this for 8 countries without Sudan; likely new for Sudan.

- **3. Sudan area-estimate disagreement ledger (official vs remote-sensing figures).**
  Question: how much do published Sudan area and production figures disagree by season and state (FAO CFSAM, FAO remote-sensing assessments, Li et al. 2026, GEOGLAM/USDA where reachable), and is disagreement largest where free imagery was dark? Why it matters: our planted_area already found up to one third disagreement for Darfur 2019/20, and I found no published reconciliation. Data: the CFSAM and FAO RS reports are on www.fao.org and openknowledge.fao.org, both blocked here (proxy 403 at 21:00:13 and 21:00:44 UTC). USDA FAS PSD/IPAD blocked (21:00:12-13). cropmonitor.org blocked (21:00:13). So this direction needs the owner to allow www.fao.org, openknowledge.fao.org and apps.fas.usda.gov first. Until then, only the figures already read via WebFetch can be cited, not machine-processed. Pre-registerable test: H1, per-state relative spread among sources is larger in states with more than 50% radar-dark land (gapwatch) than in the rest. Measure: (max-min)/median per state-season. Threshold: a one-sided permutation test at p < 0.05. Control: pre-war seasons (2019-2021), when radar was not dark. Reuses: the gapwatch per-state darkness table and the planted_area FAO parser. Safety: none. Novelty: likely new (no audit found).

- **4. Famine-evidence coverage overlay: what did free sensors see in areas the IPC classified by inference?**
  Question: for each IPC/FRC-classified Sudan area (Dec 2024, Nov 2025 and May 2026 rounds), how many free radar, optical and VIIRS-fire looks existed in the analysis window, and are the "inferred from nearby areas" or "insufficient data" areas also sensor-dark? Why it matters: it shows whether open imagery could have filled the IPC's evidence gaps or was blind there too. This is the gapwatch idea applied to famine classification. Data: IPC area lists; www.ipcinfo.org and api.ipcinfo.org are blocked (proxy 403 at 21:00:11 and 21:00:45 UTC), and foodsecurityportal.org is blocked (21:00:44). The area names are, however, in the snapshot read above. Sensor coverage comes from our existing gapwatch ledgers (Planetary Computer and ASF). Admin boundaries: geoBoundaries or OCHA CODs; HDX is known blocked (proxy 403 at 21:00:11). Pre-registerable test: H1, IPC areas flagged inferred or unclassifiable have fewer free radar looks per quarter than areas with new outcome data. Measure: Mann-Whitney on looks per km² per quarter. Threshold: p < 0.05, with the effect direction pre-set. Control: the same comparison for a placebo split (alphabetical). Reuses: gapwatch, conflict_exposure. Safety: admin-level only. Novelty: likely new.

- **5. Early-warning outage ledger (FEWS NET / IPC / DTM by country and month).**
  Question: when and where did each early-warning product stop publishing in 2025-2026, and did outages coincide with crises? Why it matters: it extends access_ledger from imagery to the warning systems themselves (FEWS NET six-month suspension, Aug 2026 country drops; IDMC funding cuts). Data: fews.net and fdw.fews.net blocked (proxy 403 at 21:00:11); dtmapi.iom.int blocked (21:00:12); api.internal-displacement.org blocked (21:00:15). This direction needs host allowances before any automated collection. For now it is a manual ledger built from news reports opened via WebFetch. Pre-registerable test: descriptive only at first (counts of country-months dark per product). Reuses: the access_ledger schema. Safety: none. Novelty: likely new as a structured dataset; news coverage exists (NPR/GPB).

## Seen, not read
- Backer & Billing (2021), Validating FEWS NET projections of food security in Africa 2009-2020, *Global Food Security* (companion to the Data in Brief paper) https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........bb56879ce6d0469a9357e7e5f7bfac3e (no claim rests on it)
- How accurate is food security early warning? Evaluation of FEWS NET accuracy in Ethiopia (Lund) https://lup.lub.lu.se/record/89ed16c8-1814-4cf3-8cad-a418c8ae7bc9
- NPR (Aug 2025), "In 1985 famine led to Live Aid and a U.S. alert plan. Trump froze it. Now it's back" https://www.npr.org/sections/goats-and-soda/2025/08/13/g-s1-82265/in-1985-famine-led-to-live-aid-and-a-u-s-alert-plan-trump-froze-it-now-its-back (robots-blocked for the fetch tool)
- Assessment of the environmental impacts of conflict-driven IDPs, Kas locality, Darfur (PLoS ONE 2024) https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11139307/
- World Vision (July 2026), The Hollowed Earth report https://www.wvi.org/sites/default/files/2026-07/The_hollowed_earth_Report.pdf (press release read, report not read; see https://www.wvi.org/newsroom/sudan/new-satellite-analysis-exposes-extreme-farmland-loss-sudan)
- FAO (2023), Geospatial assessment of cultivated cropland extent in the Sudan, July-Sept 2023 (Kumar et al.) https://openknowledge.fao.org/handle/20.500.14283/cc8795en (landing page only, no numbers)
- GEOGLAM Crop Monitor for Early Warning, September 2026 https://www.preventionweb.net/publication/documents-and-publications/geoglam-crop-monitor-early-warning-report-september-2026 (listing only)
- FAO GIEWS Country Brief Sudan (24 Sept 2026; ASI severe drought on 55-70% of cropland in Sennar/Gedaref; crop mask unnamed) https://cb.apps.fao.org/country.jsp?code=SDN (opened, but used only as context)
- Al Jazeera (31 Dec 2025), Displacement camps swell with people fleeing el-Fasher (Sanad camp-area measurements, no method) https://www.aljazeera.com/news/2025/12/31/displacement-camps-swell-with-people-fleeing-sudans-war-ravaged-el-fasher (opened; no method to cite)
- Busker et al. (2024), Predicting food security crises in the Horn of Africa using machine learning, *Earth's Future* https://civil-protection-knowledge-network.europa.eu/system/files/2024-10/earth-s-future-2024-busker-predicting-food-security-crises-in-the-horn-of-africa-using-machine-learning.pdf
- Forecasting trends in food security with real time data (arXiv 2312.00626) https://arxiv.org/html/2312.00626v3
- Meta Data for Good, Making our displacement maps more representative (2021) https://research.facebook.com/blog/2021/12/making-our-displacement-maps-more-representative
- IDMC GRID 2026 https://api.internal-displacement.org/sites/default/files/2026-05/IDMC-GRID-2026-Global-Report-on-Internal-Displacement.pdf
- Purdue (2026), Beyond the Visible Spectrum: Radar, Optical and Night-Light Satellite Monitoring of Wartime Khartoum https://docs.lib.purdue.edu/purduepolygradsymposium/2026fall/presentations/1
- Assessing the utility of ML for predicting food sufficiency: Malawi (Data & Policy) https://www.cambridge.org/core/journals/data-and-policy/article/assessing-the-utility-of-machine-learning-for-predicting-food-sufficiency-a-case-study-in-malawi/F5C674F21C9D7BE9B81257453078E527
- Fritz et al. (2024), Environ. Res. Lett. 19 084025 (cropland map comparison) https://pure.iiasa.ac.at/19951/1/Fritz_2024_Environ._Res._Lett._19_084025.pdf

## Reachability log
| UTC time (2026-12-17) | URL | result |
|---|---|---|
| 20:56 | https://ysph.yale.edu/download-file/f2198498-... (curl PDF) | proxy 403 (blocked; the report was read via WebFetch only) |
| 21:00:07 | https://planetarycomputer.microsoft.com/api/stac/v1/collections/io-lulc-annual-v02 | 200 |
| 21:00:07 | https://planetarycomputer.microsoft.com/api/stac/v1/collections/esa-worldcover | 200 |
| 21:00:08 | https://ewoc-rdm-api.iiasa.ac.at/ (WorldCereal RDM) | proxy 403 (blocked) |
| 21:00:08 | https://services.terrascope.be/ (WorldCereal products) | proxy 403 (blocked) |
| 21:00:08 | https://deafrica-services.s3.af-south-1.amazonaws.com/ | 200 (crop_mask_sahel/, crop_mask_northern/ prefixes listed 21:00:20) |
| 21:00:11 | https://fdw.fews.net/api/ | proxy 403 (blocked) |
| 21:00:11 | https://fews.net/ | proxy 403 (blocked) |
| 21:00:11 | https://data.humdata.org/ | proxy 403 (blocked, as known) |
| 21:00:11 | https://api.ipcinfo.org/ | proxy 403 (blocked) |
| 21:00:12 | https://dtmapi.iom.int/ | proxy 403 (blocked) |
| 21:00:12 | https://data.chc.ucsb.edu/products/CHIRPS-2.0/ | 404 (host reachable; path needs checking) |
| 21:00:12 | https://apps.fas.usda.gov/psdonline/app/index.html | proxy 403 (blocked) |
| 21:00:13 | https://ipad.fas.usda.gov/ | proxy 403 (blocked) |
| 21:00:13 | https://www.cropmonitor.org/ | proxy 403 (blocked) |
| 21:00:13 | https://fenixservices.fao.org/faostat/api/v1/en/ | proxy 403 (blocked) |
| 21:00:13 | https://www.fao.org/giews/ | proxy 403 (blocked) |
| 21:00:14 | https://ucdpapi.pcr.uu.se/ | 301 (reachable) |
| 21:00:15 | https://api.internal-displacement.org/ | proxy 403 (blocked) |
| 21:00:15 | https://storage.googleapis.com/ | 400 (host reachable; Dynamic World is not served there, it is Earth Engine only) |
| 21:00:19 | https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-2-l2a | 200 |
| 21:00:44 | https://www.foodsecurityportal.org/ | proxy 403 (blocked) |
| 21:00:44 | https://openknowledge.fao.org/ | proxy 403 (blocked) |
| 21:00:45 | https://www.ipcinfo.org/ | proxy 403 (blocked) |
| 21:00:45 | https://earthengine.googleapis.com/ | 404 (host reachable; needs an Earth Engine account, not usable) |
