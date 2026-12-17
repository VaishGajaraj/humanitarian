# Remote sensing of conflict damage and village burning

One paper below (Racek et al. 2025) has three test sites; only its Beirut, Mariupol and
general-limitation material is used here.
Already-cited sources (Atwal/Pfoser/Rothbart arXiv 2512.07925, Ren et al. arXiv 2003.08874, Yale HRL
razing reports, Conflict Ecology MERIP interview, UNOSAT heritage report) were not re-used, except the
CIR Sudan Witness methodology, re-opened once and kept brief because it bears on circularity.

## Reading list

### Sentinel-1 (C-band) damage mapping: what it can and cannot see

- **Ballinger, O. (2024). Open Access Battle Damage Detection via Pixel-Wise T-Test on Sentinel-1 Imagery.** arXiv:2405.06323. https://arxiv.org/abs/2405.06323 and https://arxiv.org/html/2405.06323v1 (opened 2026-12-17; full text)
  - Found: PWTT reports building-level AUC "=0.88 across Ukraine" on a labelled set of 12 cities (Ukraine, Syria, Iraq, plus one excluded here). Per-city AUC in its table: Raqqa 0.77, Aleppo 0.70, Mosul 0.76, attributed to fighting inside the reference periods. On size: "26% of the buildings in this sample are smaller than a single pixel in the Sentinel imagery." Rural areas and building materials are not tested; it says "further research must test the algorithm in Africa, Asia, and Latin America." Labels are UNOSAT points drawn on very-high-resolution (VHR) optical imagery.
  - Bears on us: confirms: the method our sudan_radar test resembles was validated only in cities with mostly concrete/masonry buildings; its own authors flag Africa and sub-pixel buildings as untested. Our North Darfur null sits outside its validated domain.
  - Label: confirmed

- **Dietrich, O., Peters, T., Sainte Fare Garnot, V., Sticher, V., Ton-That Whelan, T., Schindler, K., Wegner, J.D. (2025). An open-source tool for mapping war destruction at scale in Ukraine using Sentinel-1 time series.** Communications Earth & Environment 6. https://doaj.org/article/67000a415fbb46edae976bccea2ae672 (abstract) and arXiv full text https://arxiv.org/html/2406.02506v3 (opened 2026-12-17; full text, first 100k characters)
  - Found: Ukraine-wide model on Sentinel-1A GRD time series (Sentinel-1B excluded after its Dec 2021 failure), trained on UNOSAT VHR labels in 4 areas, tested on 14 held-out areas. At threshold 0.5: damaged-class precision 67.1%, recall 84.6%, F1 74.9%, AUC 81.3% (pixel level, as read). Only footprints over 50 m² were used because of Sentinel-1 resolution; in Chernihiv some labels were "completely missed, likely because the affected building volume was too small to be visible at Sentinel-1 resolution." It "has not been trained for patterns that occur outside of settlement areas" and flagged agricultural fields as damaged. It also notes that Chernihiv and Kharkiv (61% of its test set) were used in the original PWTT calibration.
  - Bears on us: confirms (small structures missed even in Ukraine) and method to reuse (the 50 m² floor is a published, explicit size cut we can apply to Darfur footprints). The calibration/test overlap it discloses is a published example of evaluation circularity, of a different kind from ours.
  - Label: confirmed

- **Racek, D., Zhang, Q., Thurner, P.W., Zhu, X.X., Kauermann, G. (2025). Unsupervised detection of building destruction during war from publicly available radar satellite imagery.** PNAS Nexus 4(12): pgaf367. https://pmc.ncbi.nlm.nih.gov/articles/PMC12687346/ (opened 2026-12-17; full text)
  - Found: unsupervised Sentinel-1 method; Mariupol building-level AUROC 0.992 but AUPRC 0.650 and F1 0.56-0.65 (as read). Limitations stated: "detection performance will generally be higher for larger structures than for smaller ones"; testing is still needed "including less densely built environments and varying seasonal conditions"; and "We do not recommend its application for detecting a small number of individually destroyed buildings". Snow, vegetation and flooding cause false positives.
  - Bears on us: confirms: the newest peer-reviewed Sentinel-1 destruction paper explicitly disclaims the case we tested (scattered small buildings in low-density settlements across a wide area).
  - Label: confirmed

- **Ślesiński, J., Karwowska, K., Lewińska, M. (2026). Fusion of AlphaEarth Embeddings and Sentinel-1 Time-Series for Conflict-Related Urban Damage Mapping.** ISPRS Archives XLIX-B3-2026, 1331. https://isprs-archives.copernicus.org/articles/XLIX-B3-2026/1331/2026/ (opened 2026-12-17; abstract)
  - Found: on 75,825 reference footprints in seven Ukrainian cities (damage rates 0.2% to 33.7%), PWTT alone reached mean building-level AUC 0.657; embedding change (EMD) alone 0.593; simple fusion 0.676; learned fusion 0.686 within-city but 0.614 under leave-one-city-out transfer (as read).
  - Bears on us: contradicts the headline PWTT number (0.88) and context for ours: on an independent Ukrainian test set PWTT falls to about 0.66, and learned methods lose ground when moved to a new city. A drop to chance or below in rural Darfur is in the direction this literature predicts.
  - Label: confirmed (numbers as read from abstract)

- **Washaya, P., Balz, T., Mohamadi, B. (2018). Coherence Change-Detection with Sentinel-1 for Natural and Anthropogenic Disaster Monitoring in Urban Areas.** Remote Sensing 10(7): 1026. https://mdpi.com/2072-4292/10/7/1026 (opened 2026-12-17; full text, first 100k characters)
  - Found: coherence loss in Aleppo, Damascus, Raqqa and three disaster cities, with a 0.6 threshold and no ground-truth accuracy. Limits: "In vegetated areas like forests, however, this method may not be effective as coherence is highly sensitive to change." The method "is not effective when quantifying the intensity of damage." All sites urban.
  - Bears on us: context: interferometric coherence was only shown in dense cities; in seasonally vegetated Sahel land the background decorrelates, which is a plausible reason controls can look "more changed" than razed villages (see our AUC 0.21 below).
  - Label: confirmed

- **Welsink, A.-J., Dupuis, C., Cue La Rosa, L., et al., Reiche, J. (2025). Monitoring fine-scale natural and logging-related tropical forest degradation using Sentinel-1.** Remote Sensing of Environment 328: 114878. https://orbi.uliege.be/bitstream/2268/335152/1/1-s2.0-S0034425725002822-main.pdf (opened 2026-12-17; full text)
  - Found: not conflict, but a measured size-detection curve for Sentinel-1 GRD on small 3-D structure change (canopy gaps, Panama and Central Africa): "detection rates above 65 percent for disturbances above 200 m2"; detection was "primarily driven by gap area"; smaller gaps were poorly detected with high false alarms.
  - Bears on us: method to reuse: the closest published Sentinel-1 detection-versus-object-area curve in Central African terrain. A Darfur tukul compound is typically well under 200 m² per structure (our footprints are git-ignored; this is a direction to test, not a claim).
  - Label: confirmed (as an analogue, not conflict validation)

### L-band versus C-band

- **Bagheri, S., Karimzadeh, S., Jeihouni, M., Sadegh, M., Fielding, E.J., Miura, H. (2026). Advancing disaster response with a comparative multisensor satellite imagery approach: The 2025 Palisades Fire in California.** Progress in Disaster Science 30: 100573. https://experts.boisestate.edu/en/publications/advancing-disaster-response-with-a-comparative-multisensor-satell/ (opened 2026-12-17; abstract)
  - Found: for burned-structure mapping, Sentinel-1 (C-band) coherence/texture reached 78.31% accuracy (Kappa 0.61); ALOS-2 (L-band) 84.64% (Kappa 0.73) (as read).
  - Bears on us: opens a gap: a direct published C vs L comparison on fire-destroyed buildings favours L-band, but in a dense wood-frame suburb, not mud-and-thatch villages. Supports testing NISAR on 2026 burnings.
  - Label: confirmed (abstract)

- **Sabir, A., Khati, U. (2026). Forest fire damage assessment using Sentinel-1 dual-polarimetric SAR data.** EGU General Assembly 2026, EGU26-16366. https://meetingorganizer.copernicus.org/EGU26/EGU26-16366.html (opened 2026-12-17; abstract)
  - Found: Sentinel-1 SLC time series over the January 2025 California fires, validated on CAL FIRE building damage: "VH backscatter yielding the highest agreement (precision: 0.7, F1 score: 0.4)".
  - Bears on us: confirms (weakly): VH being the most informative channel for burned buildings matches our exploratory VH darkening hint; an F1 of 0.4 even in a well-imaged US suburb shows how weak the C-band burned-building signal is.
  - Label: confirmed (abstract)

- **Rosen, P.A. and NISAR Science/Project Teams (2026). Operational Performance for Interferometric SAR Applications.** Fringe 2026 slides. https://fringe2026.esa.int/iframe-agenda/files/ID_294.pdf (opened 2026-12-17; slides)
  - Found: NISAR status at June 2026: 20 complete 12-day global cycles, over 1.4 million images; "L-band coherence is as expected: good to great often; poor when surface temporally decorrelates." No damage or conflict application shown.
  - Bears on us: context: confirms the regular 12-day L-band record our gapwatch counted; no one in NISAR's own team has shown conflict damage use yet (likely new niche).
  - Label: confirmed

### Optical detection of village burning

- **Marx, A.J. (2013). A New Approach to Detecting Mass Human Rights Violations Using Satellite Imagery.** USHMM Simon-Skjodt Center Occasional Paper No. 1. https://beta.ushmm.org/m/pdfs/20150512-marx-satellite-report.pdf (opened 2026-12-17; full text)
  - Found: Landsat ETM+ near-infrared time series over Darfur 2000-2008 dry seasons: "Near-infrared was most accurate in detecting when a village transitions." Cites earlier Marx and Loboda work detecting burning "with an accuracy of 84%"; in this study 1,757 of 2,666 villages (66%) were detected as burned at high confidence; some destruction ("trashed" villages) did not involve burning.
  - Bears on us: method to reuse: a published, fire-satellite-independent way to build a burned-village set in Darfur from free 30 m optical data. Its 66% high-confidence rate is a reference point for our 56% VIIRS hit rate.
  - Label: confirmed

- **(Authors not shown on the page read) (2019). Detecting village burnings with high-cadence smallsats: A case-study in the Rakhine State of Myanmar.** Remote Sensing Applications: Society and Environment 14: 119-125, doi:10.1016/j.rsase.2019.02.008. https://hazeportal.asean.org/?p=6758 (opened 2026-12-17; abstract)
  - Found: PlanetScope near-infrared; a village is flagged when NIR is "less than 20% of its control pair" in two sequential looks; about 7,000 images Aug-Dec 2017; estimates "within 82.5% of the ground-reference database" (a reference built by manual VHR analysis; metric not clearly defined on the page).
  - Bears on us: method to reuse: paired-control NIR drop is the same design as our controls, and can be run on free Sentinel-2 instead of Planet.
  - Label: likely (abstract only, metric ambiguous)

- **Centre for Information Resilience / Sudan Witness (undated, covers 15 Apr-15 Oct 2023). How Sudan Witness verifies and maps Sudan's burnt villages.** https://www.info-res.org/_files/ugd/186c16_a52e61646b374537ae16f45d05121cc6.pdf (opened 2026-12-17; full text) [already cited in repo; re-opened]
  - Found: FIRMS is one of three lead sources; leads are then checked with Sentinel-2, Planet and Google Earth imagery. In Sekali FIRMS showed no heat anomaly yet burn scars appeared by 1 May; "Weather conditions can prevent fire detection"; "Not all fire damage is visible in satellite imagery."
  - Bears on us: confirms the circularity risk: a confirmed-burned list seeded partly by FIRMS will over-represent fires that FIRMS saw.
  - Label: confirmed

- **Centre for Information Resilience / Myanmar Witness (2023, 29 May). Villages burn in Sagaing.** https://www.info-res.org/myanmar-witness/reports/villages-burn-in-sagaing/ (opened 2026-12-17; page)
  - Found: FIRMS heat detections confirmed three villages; three others were supported only by Sentinel-2 change and rated "partially verified"; two were unverified for lack of footage, FIRMS or imagery.
  - Bears on us: context: in practice, OSINT verification tiers depend on which sensors fired, so "confirmed" sets are sensor-conditioned.
  - Label: confirmed

- **Card, B., Al Achkar, Z., Baker, I.L., Raymond, N.A. (2015). Satellite Imagery Interpretation Guide: Intentional Burning of Tukuls.** Harvard Humanitarian Initiative. https://hhi.harvard.edu/publications/satellite-imagery-interpretation-guide-intentional-burning (opened 2026-12-17; abstract page only)
  - Found: tukul destruction "is often one of the only available indicators of the intentional targeting of civilians observable in satellite imagery." Tukuls are mud-and-thatch dwellings.
  - Bears on us: context: the target class in Darfur is mud and thatch, not the concrete buildings in every Sentinel-1 validation above.
  - Label: confirmed

### Active-fire products: published omission and detection limits

- **Schroeder, W., Oliva, P., Giglio, L., Csiszar, I.A. (2014). The New VIIRS 375 m active fire detection data product: Algorithm description and initial assessment.** Remote Sensing of Environment 143: 85-96. https://earthdata.nasa.gov/s3fs-public/imported/Schroeder_et_al_2014b_RSE.pdf (opened 2026-12-17; full text)
  - Found: commission below 1.2% for nominal-confidence pixels; omission is not quantified: "further investigation using quality reference data is required in order to quantitatively estimate those potential errors." Theoretical 50% detection curves are given by fire area and temperature; night performance better than day.
  - Bears on us: opens a gap: the founding VIIRS 375 m paper gives no omission rate, so there is no official number our 56% can be checked against. NASA's validation page (https://viirsland.gsfc.nasa.gov/Val/Fire_Val.html, opened 2026-12-17) still lists the products at "stage 1" validation.
  - Label: confirmed

- **Sofiev, M., Kouznetsov, R. (2026). Observation operator and detection limits for MODIS and VIIRS Fire Radiative Power products.** EGUsphere preprint egusphere-2026-89. https://egusphere.copernicus.org/preprints/2026/egusphere-2026-89/egusphere-2026-89-manuscript-version4.pdf (opened 2026-12-17; full text)
  - Found: "the smallest fire reliably detected at night is 0.5 MW" for VIIRS (conclusions: 0.7 MW night, 3.7 MW day); MODIS limit about 3.7 MW at nadir on clear nights, up to about 40 MW in daytime side-view. Omission typically 20-40% in fire-prone regions, VIIRS 10-20% lower than MODIS; in equatorial regions over 60% (MODIS) and 40% (VIIRS) (as read).
  - Bears on us: confirms the order of magnitude: MODIS's day/side-view limit is far above what a burning hut compound plausibly releases, consistent with our 9% MODIS hit rate; VIIRS's night limit is low enough that misses are likely timing (fire out before overpass) or cloud, not intensity. Gives us an observation operator to model expected hits.
  - Label: confirmed (preprint, under review)

- **Fu, Y., Li, R., Wang, X., Bergeron, Y., Valeria, O., Chavardès, R.D., Wang, Y., Hu, J. (2020). Fire Detection and Fire Radiative Power in Forests and Low-Biomass Lands in Northeast Asia: MODIS versus VIIRS Fire Products.** Remote Sensing 12(18): 2870. https://mdpi.com/2072-4292/12/18/2870 (opened 2026-12-17; full text, first 100k characters)
  - Found: "Among fire pixels detected by VIIRS, 65% and 83% were missed by MODIS" (forest, low-biomass land). Commission (vs Landsat burned area) falls as FRP rises.
  - Bears on us: confirms: if our MODIS hits are a subset of VIIRS hits, MODIS caught 5 of 31 VIIRS-hit villages (84% missed), right at the low-biomass figure. (Subset relation not yet checked in our data.)
  - Label: confirmed (their numbers); our comparison likely

- **Sofan, P., Bruce, D., Schroeder, W., Jones, E., Marsden, J. (2020). Assessment of VIIRS 375 m active fire using tropical peatland combustion algorithm applied to Landsat-8 over Indonesia's peatlands.** International Journal of Digital Earth 13(12): 1695-1716. https://doaj.org/article/8b86910fa5de45e3bd836ec8b331e073 (opened 2026-12-17; abstract)
  - Found: for fires under 14 ha, night VIIRS showed about 80% agreement with Landsat-8 detections; with a 375 m buffer and day+night combined, probability of detection up to 90% for larger fires (as read).
  - Bears on us: context: one of very few small-fire VIIRS detection rates against an independent reference; peat fires smoulder for hours to days, unlike a village fire, so 80% is a ceiling for long-lived small fires and our 56% for short village fires is plausibly below it.
  - Label: likely (abstract; "agreement" read as detection)

- **Li, F., Zhang, X., Kondragunta, S. (2020). Biomass Burning in Africa: An Investigation of Fire Radiative Power Missed by MODIS Using the 375 m VIIRS Active Fire Product.** Remote Sensing 12(10): 1561. https://repository.library.noaa.gov/view/noaa/42501 (opened 2026-12-17; abstract)
  - Found: MODIS "misses a considerable number of low-intensity fires across Africa"; daily MODIS FRP underestimated by at least 42.8% vs VIIRS; swath gaps cost about 12.5% of monthly FRP.
  - Bears on us: confirms: African low-intensity fires are where MODIS fails; supports dropping MODIS as a village-burning sensor.
  - Label: confirmed (abstract)

- **Ramo, R., Roteta, E., Bistinas, I., van Wees, D., Bastarrika, A., Chuvieco, E., van der Werf, G.R. (2021). African burned area and fire carbon emissions are strongly impacted by small fires undetected by coarse resolution satellite data.** PNAS 118(9): e2011160118. https://pmc.ncbi.nlm.nih.gov/articles/PMC7936338 (opened 2026-12-17; full text)
  - Found: Sentinel-2 small-fire product mapped 4.89 Mkm² burned in sub-Saharan Africa 2016, "80% higher than the BA detected by the MCD64A1C6 product (2.72 Mkm2)"; fires under 100 ha were 41.35% of Sentinel-2 burned area but 4.77% in MODIS.
  - Bears on us: method to reuse: the FireCCISFD Sentinel-2 small-fire approach is a sensor-independent reference for small burns; 2016 only, so it cannot test 2023-24 Darfur directly.
  - Label: confirmed

- **Giglio, L., Boschetti, L., Roy, D.P., Hall, J.V., Zubkova, M., Humber, M., Huang, H., Oles, V. (2025). The NASA VIIRS burned area product, global validation, and intercomparison with the NASA MODIS burned area product.** Remote Sensing of Environment 331: 115006. https://geog.umd.edu/sites/geog.umd.edu/files/pubs/1-s2.0-S0034425725004109-main.pdf (opened 2026-12-17; full text)
  - Found: "the VIIRS fire pixels in general are arranged in smaller clusters often only one or two 500-m grid cells in size"; VIIRS may undersample the daily fire cycle vs MODIS Terra+Aqua.
  - Bears on us: context: diurnal undersampling by VIIRS (fewer overpass times) is a published mechanism for missing brief fires such as a village burning.
  - Label: confirmed

### Machine-learning damage benchmarks and domain shift

- **Benson, V., Ecker, A. (2020). Assessing out-of-domain generalization for robust building damage detection.** arXiv:2011.10328. https://ar5iv.labs.arxiv.org/html/2011.10328 (opened 2026-12-17; full text)
  - Found: on xBD, xView2 score fell from 0.74 in-domain to 0.44 out-of-domain for a two-stream ResNet50; "IID performance is not a good indicator for OOD performance."
  - Bears on us: context: even within natural disasters, models trained on xBD lose much of their skill on unseen events; a Darfur village is further out of domain than any xBD event.
  - Label: confirmed

- **Chen, H., Song, J., Dietrich, O., et al., Yokoya, N. (2025). Bright: a globally distributed multimodal building damage assessment dataset with very-high-resolution for all-weather disaster response.** Earth System Science Data 17: 6217-6253. https://essd.copernicus.org/articles/17/6217/2025/ (opened 2026-12-17; full text, first 100k characters)
  - Found: 4,246 pre-event optical / post-event commercial SAR (Capella, Umbra; 0.3-1 m) pairs over 14 events including armed conflict; zero-shot transfer is "inherently challenging"; conflict events score low on "Destroyed", attributed to few training samples.
  - Bears on us: opens a gap: the main multimodal benchmark has little conflict data and no rural African settlement class (not seen in the part read); free-sensor (10 m) rural burning has no benchmark.
  - Label: confirmed

- **Dietrich, O., Alfredsson, M., Arens, E., Metzger, N., Peters, T., Scheibenreif, L., Wegner, J.D., Schindler, K. (2025). The Potential of Copernicus Satellites for Disaster Response: Retrieving Building Damage from Sentinel-1 and Sentinel-2.** arXiv:2511.05461. https://arxiv.org/abs/2511.05461v1 (opened 2026-12-17; abstract)
  - Found: xBD-S12, 10,315 pre/post pairs at about 10 m from Sentinel-1/2 matched to xBD; concludes "Copernicus images are a viable data source for rapid, wide-area damage assessment" (no numbers on the abstract page).
  - Bears on us: method to reuse: a ready free-sensor benchmark (natural disasters) against which a Darfur burning test set could be compared as an out-of-domain case.
  - Label: confirmed (abstract)

- **Mueller, H., Groeger, A., Hersh, J., Matranga, A., Serrat, J. (2021). Monitoring war destruction from space using machine learning.** PNAS 118(23): e2025400118. https://pmc.ncbi.nlm.nih.gov/articles/PMC8201876 (opened 2026-12-17; full text)
  - Found: CNN on VHR imagery for Syrian cities trained on UNOSAT "destroyed" points; AUC 0.92, but average precision 0.43 on the realistic unbalanced test set; per-city precision 11.7% (Daraa) to 68.0% (Hama); likens the task to "looking for a needle in a haystack" when under 1% of a city is destroyed.
  - Bears on us: context: rarity drives precision down even with VHR; AUC alone (our metric) hides this. Our report should add precision at realistic base rates.
  - Label: confirmed

- **Manzini, T., Perali, P., Karnik, R., Johnson, S., Murphy, R.R. (2026). Looks Can be Deceiving: Annotator and Reviewer Performance Across Imagery Sources in Crowd-Sourced Aerial Damage Assessment.** HCOMP 2026. https://arxiv.org/pdf/2608.14942 (opened 2026-12-17; full text)
  - Found: across 9 disasters, the consensus committee revised 36.95% of initial satellite labels vs 25.27% of crewed-aircraft labels; revision rates "rise steeply from higher- to lower-resolution sources."
  - Bears on us: context: "confirmed" damage labels from satellite imagery carry substantial disagreement themselves; a reference-set error rate should be part of any detection estimate.
  - Label: confirmed

- **Chamberlain, H.R., Darin, E., Adewole, W.A., Jochem, W.C., Lazar, A.N., Tatem, A.J. (2024). Building footprint data for countries in Africa: To what extent are existing data products comparable?** Computers, Environment and Urban Systems 110: 102104. https://eprints.soton.ac.uk/488295/2/1-s2.0-S0198971524000334-main.pdf (opened 2026-12-17; full text, first 100k characters)
  - Found: "the disparity in count of grid cells with building footprints generally increases for rural settings"; Microsoft coverage better urban than rural; small-building completeness not directly tested.
  - Bears on us: method to reuse / caution: any per-village size analysis in Darfur depends on which footprint product is used; Google and Ecopia hold more rural footprints than Microsoft.
  - Label: confirmed

## Active now (2025-2026)

- **Sudan, open-sensor damage monitoring is mostly VHR or optical, not radar.** IMPACT Initiatives' El Obeid building damage map (12 May 2026, Pleiades 30 cm, Dec 2022 vs Feb 2026: 726 destroyed, 1,111 severely damaged as read; https://repository.impact-initiatives.org/document/impact/07c08db5/IMPACT_SDN__Map_El_Obeid_Building_Damage_Assessment_May__2026-2.pdf, opened 2026-12-17). Yale HRL's one-year El Fasher report (Oct 2026, reported by Dabanga via AllAfrica, https://allafrica.com/stories/202610300072.html, opened 2026-12-17) used Sentinel-2 NDVI (9.02% vegetation rise in the city as a sign that daily activity stopped) plus VHR. Al Jazeera's Gezira "breadbasket" investigation (4 May 2026, https://www.aljazeera.com/economy/2026/5/4/satellite-imagery-reveals-how-sudans-war-scorched-its-breadbasket, opened 2026-12-17) used Sentinel-2 NDVI and Planet. **Our distinct angle:** none of these reports how often the free sensor saw the place at all; gapwatch plus a per-site "looks before/after" count is the missing denominator.
- **Independent confirmation of our Khartoum radar gap.** Hu (2026), Purdue Polytechnic poster, "Beyond the Visible Spectrum: Radar, Optical and Night-Light Satellite Monitoring of Wartime Khartoum" (https://docs.lib.purdue.edu/purduepolygradsymposium/2026fall/presentations/1, opened 2026-12-17; abstract): "Radar was limited by a gap of more than two years in image coverage." VIIRS night lights fell by about two-thirds. Agrees with our zero-image finding for Khartoum 2023-24 (label: confirmed that they report a >2-year gap; cause not stated).
- **Ukraine-wide Sentinel-1 damage is now routine;** the 2026 push is fusion with foundation-model embeddings (Ślesiński et al. 2026, above), which still transfers poorly between cities. **Distinct for us:** an honest out-of-domain audit (rural Sahel, mud/thatch) of the open Ukraine tools, reported as a size/density detection curve rather than one AUC.
- **NISAR operations.** Public L-band release began 20 July 2026 via ASF (https://www.earthdata.nasa.gov/news/nisar-l-band-data-released-expanding-record-surface-changes, opened 2026-12-17); Urgent Response products are triggered by USGS earthquake and volcano alerts only (Fielding et al., Fringe 2026, https://fringe2026.esa.int/iframe-agenda/files/ID_499.pdf, opened 2026-12-17). No conflict trigger exists. **Distinct for us:** a first public check of whether NISAR's regular 12-day coverage (not urgent response) shows village burnings that C-band missed. Likely new: not found in my search.
- **Detection-limit modelling of fire products** (Sofiev & Kouznetsov 2026 preprint, open review) is active; nobody in my search has applied such an observation operator to conflict fires. Likely new.

## Where our results sit against this literature

- **Sentinel-1 null on 41 burned North Darfur villages is consistent with published limits.** Every Sentinel-1 damage method found (Ballinger 2024; Dietrich et al. 2025; Racek et al. 2025) was validated in cities, mostly on masonry; Racek et al. explicitly advise against using it for a small number of scattered destroyed buildings, Dietrich et al. drop footprints under 50 m² and report small-building misses, and Ballinger reports 26% of even urban buildings are sub-pixel. The independent Ukrainian test of PWTT (Ślesiński et al. 2026) gives AUC about 0.66, not 0.88. A rural mud/thatch null is the expected outcome; likely new is that it has been measured with a pre-registered test on confirmed razings (not found in my search).
- **Our AUC of 0.21 is not just "no signal"; it is a reversed signal.** Burned villages looked less changed than controls. Washaya et al. (2018) and Dietrich et al. (2025) both report that vegetation and farmland produce change that mimics damage; seasonal Sahel vegetation around controls is a plausible cause (likely; to be tested). This should be stated in the write-up, and controls matched on surrounding land cover.
- **The VH-darkening hint has published support in kind:** Sabir & Khati (2026) found VH backscatter the most informative Sentinel-1 channel for burned buildings, but only at F1 0.4 in California. Our ~0.3 dB hint should stay exploratory.
- **L-band should do better in principle** (Bagheri et al. 2026: ALOS-2 84.6% vs Sentinel-1 78.3% for fire-damaged structures), but no rural-conflict L-band test was found; the free annual ALOS PALSAR mosaic on Planetary Computer ends in 2021, so it cannot test 2024 Darfur.
- **VIIRS 56% / MODIS 9% agrees with the direction of every published comparison** but there is no published omission rate for VIIRS 375 m to match exactly: Schroeder et al. (2014) did not quantify omission and NASA still lists stage-1 validation. Sofiev & Kouznetsov (2026) estimate VIIRS omission typically 20-40% for fire-prone regions; Sofan et al. (2020) found about 80% for small but long-lived peat fires. Our 44% VIIRS miss for short village fires is higher, which fits brief fires plus 1-2 overpasses a night (likely). MODIS missing about 84% of what VIIRS saw (if subset) matches Fu et al. (2020, 83% in low-biomass land) and Li et al. (2020) on African low-intensity fires.
- **Optical NIR methods outperform both fire products on published numbers:** Landsat NIR caught 66% of Darfur villages at high confidence (Marx 2013); Planet NIR 82.5% agreement in Rakhine (2019). These are fire-satellite-independent, so they are the obvious route out of our circularity.
- **Circularity: no one has measured it for burned-village sets** (likely new: not found in my search). Published sources acknowledge the ingredients: CIR uses FIRMS as one of three lead sources and documents a FIRMS-silent burning (Sekali); Myanmar Witness verification tiers depend on whether FIRMS fired; Dietrich et al. disclose that 61% of their test set overlapped PWTT calibration. Our "upper bound" label on 56% is correct and could be turned into a measured bias.
- **Rarity matters more than AUC:** Mueller et al. (2021) show AUC 0.92 but precision 0.43 at realistic base rates. Our ledger should report precision at the base rate of burning among all Darfur villages, not only AUC against balanced controls.
- **Reference sets themselves are noisy:** satellite damage labels were revised 37% of the time at first review (Manzini et al. 2026). "Confirmed by Yale HRL" should be carried as a high-quality but not error-free reference.

## Candidate directions (new or deeper)

- **1. A fire-satellite-independent burned-village set, and the VIIRS hit rate on it.**
  Question: what share of Darfur village burnings found only by optical NIR change does VIIRS flag? Why it matters: turns our 56% "upper bound" into a measured circularity bias, which no published study has done. Data: Sentinel-2 L2A on Planetary Computer (https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-2-l2a, 200 at 2026-12-17T21:01:29Z); VIIRS I-band fire EDR in NOAA's open bucket, prefix VIIRS_EFIRE_VIIRSI_EDR/ (https://noaa-nesdis-snpp-pds.s3.amazonaws.com, 200 at 21:01:32Z; NOAA-20 bucket noaa-nesdis-n20-pds 200 at 21:01:32Z; file layout under the prefix not yet inspected); village locations from the existing git-ignored footprints. NASA FIRMS archive is blocked here (firms.modaps.eosdis.nasa.gov, proxy 403 at 21:01:33Z). Pre-registerable test: H1: VIIRS hit rate (within 1 km, ±3 days of the NIR-drop window) on NIR-only-detected burnings is lower than on the HRL set; measure the difference with village-level bootstrap 95% CI; threshold: report as bias if the CI excludes 0; control: Marx/Rakhine-style paired unburned villages for the NIR detector's false-alarm rate (must be under 10% or the NIR set is not used). Reuses: sudan_radar village list and controls, fire-hit code. Safety: aggregate rates only; no village coordinates or names of unpublished sites. Novelty: NIR method is prior art (Marx 2013; Rakhine 2019); measuring fire-product circularity with it is likely new.

- **2. "Fire gapwatch": were VIIRS misses predictable from overpass timing, scan angle and cloud?**
  Question: for each confirmed burning window, how many clear night VIIRS looks near nadir existed? Why it matters: separates "the fire was too small" from "nobody looked", the same distinction gapwatch makes for radar. Data: NOAA open buckets, prefixes VIIRS-JRR-CloudMask/, VIIRS-IMG-GEO-TC/, VIIRS_EFIRE_VIIRSI_EDR/ (200 at 21:01:32Z); Sofiev & Kouznetsov (2026) detection-limit curves for the observation operator. Pre-registerable test: H1: villages VIIRS missed had fewer clear night overpasses with scan angle under ~30 degrees inside the window than villages it caught; measure: logistic regression of hit on clear-night-look count; threshold: odds ratio CI excludes 1; control: same model on 2021 (pre-war) agricultural fires in the same districts. Reuses: gapwatch per-window look counting; conflict_exposure joins. Safety: aggregate only. Novelty: detection-limit operators exist (Sofiev 2026); applying one to conflict-fire omission is likely new.

- **3. Sentinel-1 detection-versus-size curve and the reversed AUC.**
  Question: does Sentinel-1 separation rise with village built-up area, and is the AUC 0.21 reversal caused by vegetation change around controls? Why it matters: converts our null into a published-style detection curve (like Welsink et al. 2025 for canopy gaps) and tests a concrete alternative explanation. Data: Sentinel-1 RTC on Planetary Computer (200 at 21:01:30Z); Google Open Buildings v3 (storage.googleapis.com, 200 at 21:01:33Z) and Microsoft buildings on Planetary Computer (200 at 21:01:32Z); Sentinel-2 NDVI for control vegetation (200). Pre-registerable test: H1: AUC in the top built-area tercile exceeds 0.6; H2: after matching controls on pre-event NDVI change, AUC moves toward 0.5; measure AUC with bootstrap CI per tercile; control: the existing unburned set. Note the small n (41) gives wide CIs: pre-register that as a limitation. Reuses: sudan_radar. Safety: footprints stay git-ignored; publish curve only. Novelty: size limits are acknowledged (Racek 2025; Dietrich 2025) but no rural size curve found; likely new.

- **4. NISAR L-band check on 2026 village burnings (needs Earthdata login).**
  Question: does NISAR 12-day L-band HV/coherence change separate 2026 burned villages from controls where Sentinel-1 did not? Why it matters: Bagheri et al. (2026) show L-band beats C-band on burned structures in a suburb; no rural conflict test exists. Data: NISAR GCOV/GUNW via ASF. Reachability: ASF search API api.daac.asf.alaska.edu proxy 403 at 21:01:32Z here; downloads also need a NASA Earthdata login only the owner can provide. Planetary Computer's ALOS PALSAR mosaic ends 2021 (checked 21:02:20Z), so it cannot substitute. Confirmed 2026 burnings would need a published reference (CIR or HRL 2026 reports). Pre-registerable test: H1: NISAR AUC > Sentinel-1 AUC on the same villages and windows by at least 0.1; control: paired unburned villages. Reuses: sudan_radar, gapwatch NISAR coverage counts. Safety: aggregate. Novelty: likely new (not found).

- **5. Out-of-domain audit of open Ukraine damage tools on Sudanese towns (partly blocked).**
  Question: how do PWTT-style and Dietrich-style Sentinel-1 detectors score on Sudanese towns with VHR assessments (El Obeid, El Fasher)? Why it matters: tests transfer to Sahel building stock with a public denominator, and interacts with our 2023-24 radar gap. Data: Sentinel-1 RTC on Planetary Computer (200); reference assessments are on blocked hosts (UNOSAT www.unosat.org proxy 403 at 21:02:20Z; IMPACT repository proxy 403 at 21:02:20Z; HDX data.humdata.org proxy 403 at 21:01:34Z), so this needs the owner to allow one of them. Pre-registerable test: AUC and precision at realistic base rate vs the reference; threshold AUC 0.7 (the Syria/Iraq level in Ballinger 2024); control: pre-war placebo windows. Reuses: gapwatch (which windows had looks), sudan_radar. Safety: town-level aggregate only. Novelty: prior art exists for Ukraine/Syria/Iraq; Sudan test likely new.

## Seen, not read
- Ballinger, PWTT ICLR workshop version https://oballinger.github.io/PWTT/images/PWTT_ICLR.pdf (no claim rests on it)
- Bellingcat, How to identify burnt villages by satellite imagery (2018) https://www.bellingcat.com/resources/how-tos/2018/09/04/identify-burnt-villages-satellite-imagery%e2%80%8a-case-studies-california-nigeria-myanmar/ (no claim rests on it)
- "Eyes in the sky on Tigray, Ethiopia" Science of Remote Sensing (2024) https://doaj.org/article/855cb05af5d243f596e9f45ffe4a37b4: abstract opened, but it is about cropland loss, not burning; authors not shown (no claim rests on it)
- Mouradi & Kshirsagar (2026) cross-disaster domain adaptation https://arxiv.org/abs/2603.14694: abstract opened; natural disasters only (no claim rests on it)
- Li et al. "Enhancing burned area monitoring with VIIRS dataset: a case study in Sub-Saharan Africa" https://openresearch-repository.anu.edu.au/entities/publication/d5a016c0-285b-4aff-9226-f0a99d0e2c2c (no claim rests on it)
- Roteta et al. small fire database for Sub-Saharan Africa from Sentinel-2 https://pubmed.ncbi.nlm.nih.gov/35817109/ (no claim rests on it)
- Comprehensive study of damage assessment using coherence (SPIE 2024) https://spiedigitallibrary.org/conference-proceedings-of-spie/13195/131950M/Comprehensive-study-of-the-damage-assessment-using-coherence-and-land/10.1117/12.3031495.full (no claim rests on it)
- Myanmar Witness, "Civilian infrastructure and food supplies destroyed in Myanmar military arson attacks" https://www.info-res.org/myanmar-witness/reports/civilian-infrastructure-and-food-supplies-destroyed-in-myanmar-military-arson-attacks/ (no claim rests on it)

## Reachability log
| UTC time | URL | result |
|---|---|---|
| 2026-12-17T20:56Z | https://directreadout.sci.gsfc.nasa.gov/publications_documents/Schroeder_et_al_2014b_RSE.pdf | proxy 403 (blocked; same paper read via earthdata.nasa.gov copy through WebFetch) |
| 2026-12-17T21:01:29Z | https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-2-l2a | 200 |
| 2026-12-17T21:01:30Z | https://planetarycomputer.microsoft.com/api/stac/v1/collections/sentinel-1-rtc | 200 |
| 2026-12-17T21:01:31Z | https://planetarycomputer.microsoft.com/api/stac/v1/collections/alos-palsar-mosaic | 200 (temporal extent 2015-2021, checked 21:02:20Z) |
| 2026-12-17T21:01:32Z | https://planetarycomputer.microsoft.com/api/stac/v1/collections/ms-buildings | 200 |
| 2026-12-17T21:01:32Z | https://noaa-nesdis-snpp-pds.s3.amazonaws.com/?list-type=2&max-keys=5&prefix=VIIRS-I | 200 (bucket lists VIIRS_EFIRE_VIIRSI_EDR/, VIIRS-JRR-CloudMask/, VIIRS-I*-SDR/) |
| 2026-12-17T21:01:32Z | https://noaa-nesdis-n20-pds.s3.amazonaws.com/?list-type=2&max-keys=5 | 200 |
| 2026-12-17T21:01:32Z | https://api.daac.asf.alaska.edu/services/search/param?platform=NISAR&maxResults=1&output=json | proxy 403 (blocked) |
| 2026-12-17T21:01:33Z | https://firms.modaps.eosdis.nasa.gov/ | proxy 403 (blocked) |
| 2026-12-17T21:01:33Z | https://storage.googleapis.com/open-buildings-data/v3/score_thresholds_s2_level_4.csv | 200 |
| 2026-12-17T21:01:34Z | https://huggingface.co/api/datasets?search=xbd&limit=3 | 200 |
| 2026-12-17T21:01:34Z | https://data.humdata.org/ | proxy 403 (blocked) |
| 2026-12-17T21:02:20Z | https://www.unosat.org/products/ | proxy 403 (blocked) |
| 2026-12-17T21:02:20Z | https://repository.impact-initiatives.org/ | proxy 403 (blocked; the El Obeid PDF was read via WebFetch, not curl) |
| 2026-12-17T21:02:20Z | https://planetarycomputer.microsoft.com/api/stac/v1/collections/alos-palsar-mosaic/items?limit=1 | 200 |
