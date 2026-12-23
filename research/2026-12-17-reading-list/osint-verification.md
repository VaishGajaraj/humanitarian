# OSINT verification methods and photo geolocation / chronolocation

All sources below were opened in this session on 2026-12-17. Where the text came through a fetch
summary rather than the PDF itself, numbers are as the page was read and are labelled "likely" if I
could not check them against the full text.

## Reading list

### Standards and in-house methodologies (what "verified" means)

- **OHCHR and UC Berkeley Human Rights Center (2022 UN library record; 2020 advance text). Berkeley Protocol on Digital Open Source Investigations.** United Nations, HR/PUB/20/2. https://digitallibrary.un.org/record/3973652?ln=en (record) and https://unipd-centrodirittiumani.it/public/docs/OHCHR_BerkeleyProtocol.pdf (opened 2026-12-17; page | full text, verification chapter not reached in what was read)
  - Found: The UN library lists the Protocol with year 2022 and symbol HR/PUB/20/2; no note of a revised edition. The text read sets general standards: "Accuracy is often improved through the use and testing of multiple working hypotheses and/or peer review", and "Every piece of information should be assessed in terms of its reliability, relevance and probative value."
  - Bears on us: context / method to reuse. The Protocol asks for documented process and peer review but sets no error rate or benchmark; our geolocate test (527 Bellingcat/CIR items) is a measurement the Protocol does not supply.
  - Label: confirmed (that it sets no numeric standard in the parts read; the verification chapter on p. 63 was not reached, so "likely" for the whole document)

- **Bellingcat and Global Legal Action Network, Justice and Accountability Unit (Dec 2022). Methodology for Online Open Source Investigations into Incidents Taking Place in Ukraine Since 24 February 2022.** Bellingcat. https://www.bellingcat.com/app/uploads/2022/12/JA-Manual-for-PUBLICATION.pdf (opened 2026-12-17; full text, first ~100k characters)
  - Found: Geolocation and chronolocation are steps of the verification phase; findings carry wording of confidence, not grades: "We will not attribute formal confidence gradings or degrees of likelihood to any findings or conclusions." Reviews by named reviewing investigators, team leader and legal team.
  - Bears on us: context: the ground truth we test against (Bellingcat's Ukraine civilian-harm set) has no per-item confidence field, so our "truth" is a single verified point with unknown error. Our results should say so.
  - Label: confirmed

- **Centre for Information Resilience (project launched Jan 2022; page undated). Eyes on Russia: documenting Russia's war on Ukraine.** CIR. https://www.info-res.org/eyes-on-russia/articles/eyes-on-russia-documenting-russias-war-on-ukraine/ (opened 2026-12-17; page)
  - Found: Steps: collection, auto-archiving, SHA3-512 hashing, geolocation against satellite and Street View, chronolocation (described as "less definitive than geolocation"), senior review. Over 20,000 items collected, more than half verified. No graded confidence and no correction policy described on the page.
  - Bears on us: context: the other half of our ground truth; chronolocation is acknowledged by CIR itself as the weaker step, which supports a chronolocation test (direction 3).
  - Label: confirmed

- **Koenig, A. and Freeman, L. (2023). Cutting-Edge Evidence: Strengths and Weaknesses of New Digital Investigation Methods in Litigation.** Berkeley Human Rights Center (journal article page). https://humanrights.berkeley.edu/publications/cutting-edge-evidence-strengths-and-weaknesses-of-new-digital-investigation-methods-in-litigation/ (opened 2026-12-17; abstract page)
  - Found: Warns of "fact-finders who over-rely on experts' conclusions" and says "digital evidence should be triangulated with physical, testimonial, or other documentary evidence whenever possible." No error rates given on the page.
  - Bears on us: opens a gap: the legal literature names reliability as the issue but, in what I read, cites no measured geolocation error rate.
  - Label: confirmed (abstract page only)

- **Lee, T., Koltai, K. and Fiorella, G. (Bellingcat), republished by GIJN (13 Sep 2024). Seven Deadly Sins of Bad Open Source Research.** GIJN. https://gijn.org/stories/seven-deadly-sins-of-bad-open-source-research/ (opened 2026-12-17; full text)
  - Found: Lists failure modes including "Incorrectly Using Tools and Interpreting Data" and "Racing to Be First at Any Cost"; examples include clouds in satellite images read as craters and routine fires in NASA FIRMS read as attacks. "Mistakes should be no cause for surprise or shame." No mis-geolocation rate given.
  - Bears on us: confirms (qualitatively) our fire-satellite caution in sudan_radar (FIRMS hits need context); context for an error-rate gap.
  - Label: confirmed

### Measured accuracy of AI geolocation on real verification work (2025-2026)

- **Postma, F. and Ramalho, M. (22 Oct 2026). Can LLMs Supercharge Geolocations? Our Tests Show Big Improvements But Humans Remain Key.** Bellingcat. https://www.bellingcat.com/resources/how-tos/2026/10/22/can-llms-supercharge-geolocations-our-tests-show-big-improvements-but-humans-remain-key/ (opened 2026-12-17; full text)
  - Found: 52 unpublished photos, no landmarks, some in snow/fog/night; one coordinate per model. Several models put at least 10 of 52 within 1 km; top models put over half within 25 km. A Bellingcat agent with satellite-tile and OpenStreetMap-comparison skills beat its base model. "AI models remain a useful assistant rather than a tool we can blindly delegate geolocations to." Notes real military footage often comes from remote areas the test did not cover; no per-region breakdown.
  - Bears on us: confirms and opens a gap: the "OpenStreetMap comparison" step is the same family as our clue search, but Bellingcat reports no measure of how much the map step narrows, nor how it varies with map completeness. That is exactly our geolocate measurement.
  - Label: confirmed (numbers as the page was read)

- **Postma, F. (Bellingcat), republished by GIJN (3 Sep 2025). Updated test of 24 LLMs for geolocation.** GIJN. https://gijn.org/stories/updated-test-24-llms-ai-geolocation/ (opened 2026-12-17; full text)
  - Found: ~20 of Bellingcat's own holiday photos, 24 models scored 0-10; Google AI Mode best; most models hallucinated at some point. "Users should not rely solely on the answers provided by LLMs."
  - Bears on us: context: small, Europe-heavy test set; our 527 conflict items are a larger, harder benchmark than published newsroom tests.
  - Label: confirmed

- **Chandrasekar, A. and Jaźwińska, K. (26 Aug 2025). Why AI models are bad at verifying photos.** Columbia Journalism Review, Tow Center. https://www.cjr.org/tow_center/why-ai-models-are-bad-at-verifying-photos.php (opened 2026-12-17; full text)
  - Found: 10 authentic agency news photos, 7 chatbots, 280 queries; only 14 answers got location, date and photographer all right; models better on location than date; every model called at least one real photo AI-generated. "all seven models failed to consistently correctly identify the provenance of the photos."
  - Bears on us: confirms that date (chronolocation) is weaker than place; also a false-positive warning for any AI-fake detector (direction 4).
  - Label: confirmed

### Map-data completeness: Africa vs Europe, and what Overture actually contains

- **Herfort, B., Lautenbach, S., Porto de Albuquerque, J., Anderson, J. and Zipf, A. (2023). A spatio-temporal analysis investigating completeness and inequalities of global urban building data in OpenStreetMap.** Nature Communications 14, 3985. https://link.springer.com/10.1038/s41467-023-39698-6 (opened 2026-12-17; abstract + results as summarised) and HeiGIT note https://heigit.org/new-publication-in-nature-communication-on-the-unequal-distribution-of-building-data-in-osm/ (page)
  - Found: 13,189 urban centres. "For 1,848 urban centres (16% of the urban population), OSM building footprint data exceeds 80% completeness." Regional average completeness as read: Europe & Central Asia 71%, North America 64%, Sub-Saharan Africa 30%, Latin America & Caribbean 20%, East Asia & Pacific 20%, Middle East & North Africa 12%, South Asia 9%. HeiGIT: Heidelberg ~97%, Santiago de Chile just above 25%; humanitarian mapping is "over 50%" of urban building data in Sub-Saharan Africa.
  - Bears on us: confirms the direction of our geolocate finding (clue search works worse where maps are thin) but only by analogy: it measures building footprints, not the named places and tags our clue search matches. Also shows Africa is not uniformly worst (South Asia and MENA lower), so a "Global South" story is too coarse.
  - Label: likely (regional numbers came through a summary of the article; the 1,848 quote is verbatim)

- **HeiGIT (27 Aug 2024). Analysis of OSM building data completeness using new data.** HeiGIT blog. https://heigit.org/analysis-of-osm-building-data-completeness-using-new-data/ (opened 2026-12-17; page)
  - Found: Repeat with May 2024 data: average completeness per urban centre rose 2.8% since Jan 2023; Sub-Saharan Africa and MENA among the largest gains (5-6.1%). "Europe, Central Asia and North America all had relatively high completeness, with values above 50% per urban center."
  - Bears on us: method to reuse: the per-urban-centre completeness index is the covariate we lack. Note the page gives worldwide 21% for the first study while the article results read as ~24%; I could not reconcile.
  - Label: likely

- **HeiGIT (23 Jan 2025). OSM Completeness with Overture Maps Data.** HeiGIT blog. https://heigit.org/?p=33507 (opened 2026-12-17; page)
  - Found: Splits Overture buildings by source (OSM vs all others) to estimate the OSM share; completeness "varies significantly by location"; five-city demo, DuckDB pipeline.
  - Bears on us: method to reuse: the same source split can be run on the Overture release we already query (direction 1), giving a per-city "how much of this map is community-mapped" covariate without ohsome (which is blocked here).
  - Label: confirmed

- **Chamberlain, H. R., Darin, E., Adewole, A., Jochem, W. C., Lazar, A., Tatem, A. J. et al. (2023). Building footprint data for countries in Africa: to what extent are existing data products comparable?** University of Southampton eprint (journal not named on page). https://eprints.soton.ac.uk/488295/ (opened 2026-12-17; abstract)
  - Found: "Our results show that the available building footprint data products are not interchangeable." Notes "considerable spatial heterogeneity in building footprint coverage and completeness" across African countries and settlement types.
  - Bears on us: context: Overture's buildings mix OSM with ML products whose agreement varies; a result on Overture in one African city may not transfer to another.
  - Label: confirmed (abstract only)

- **Overture Maps Foundation (page as of Dec 2026). Places guide.** Overture docs. https://docs.overturemaps.org/guides/places (opened 2026-12-17; page)
  - Found: ~99 million places (Dec 2026 table), largest sources Meta (~63M), BrightQuery (~17M), Foursquare (~10M), Microsoft (~5.8M); "The theme contains no OpenStreetMap data." Coverage is global but "Ongoing coverage measurements are in progress"; known duplicates, "high junk rate", confidence score not calibrated across providers; no country figures yet.
  - Bears on us: opens a gap: our clue search's named-place layer is not OSM, so OSM completeness studies do not directly measure it, and Overture itself has published no per-country completeness. Measuring it against our verified points is likely new.
  - Label: confirmed

- **Overture Maps Foundation (page as of Dec 2026). Buildings guide.** Overture docs. https://docs.overturemaps.org/guides/buildings (opened 2026-12-17; page)
  - Found: ~2.5 billion buildings; OSM has "the highest conflation priority", ML footprints (Microsoft, Google) fill gaps; ML footprints' lower precision is "most pronounced in the Global South"; match rule IoU > 0.5.
  - Bears on us: method to reuse: per-feature source tags let us compute the OSM vs ML share per city (direction 1).
  - Label: confirmed

- **Alpherts, T., Ghebreab, S. and Van Noord, N. (2025). Artifacts of Idiosyncracy in Global Street View Data.** ACM FAccT 2025. https://arxiv.org/pdf/2505.11046 (opened 2026-12-17; full text as summarised)
  - Found: 28 cities; street-view coverage is uneven within cities; Accra only ~40% of streets on Google Street View; North African cities excluded for lack of coverage; Mapillary coverage generally much lower than GSV and differently distributed. "the idiosyncrasies of a city propagate to the available street view data".
  - Bears on us: context: any street-level reference set (OSV-5M is Mapillary-derived) is thinner and differently biased in African cities, so a benchmark built on it inherits the same gap we measured.
  - Label: likely (numbers via summary)

### Geolocation benchmarks and their regional bias

- **Astruc, G., Dufour, N., Siglidis, I. et al., Landrieu, L. (2024). OpenStreetView-5M: The Many Roads to Global Visual Geolocation.** CVPR 2024. https://openaccess.thecvf.com/content/CVPR2024/html/Astruc_OpenStreetView-5M_The_Many_Roads_to_Global_Visual_Geolocation_CVPR_2024_paper.html and https://arxiv.org/abs/2404.18873v1 (opened 2026-12-17; abstract) and dataset card https://huggingface.co/datasets/osv5m/osv5m (page)
  - Found: >5.1M street-view images, 225 countries/territories, "we enforce a strict train/test separation"; card licence cc-by-sa-4.0. I read the first bytes of the public test.csv: columns include country, region, city, captured_at, land_cover, climate, drive_side, creator_username; thumbnail URLs point to Mapillary's CDN (so Mapillary-sourced, my inference from the URLs).
  - Bears on us: method to reuse: open, licensed ground truth with capture times, usable for a chronolocation test (direction 3) and for a global "how often does a clue search narrow to a handful" test (direction 2).
  - Label: confirmed (columns seen directly); likely (Mapillary source, inferred)

- **Salgado Uribe, X., Bosch, M. and Chenal, J. (2024). Regional biases in image geolocation estimation: a case study with the SenseCity Africa dataset.** arXiv 2404.02558. https://arxiv.org/abs/2404.02558v1 (opened 2026-12-17; abstract)
  - Found: "Our findings show that the ISNs model tends to over-predict image locations in high-income countries of the Western world"; accuracy drops at all scales vs Im2GPS3k; worst in Sub-Saharan Africa.
  - Bears on us: confirms that learned geolocators share our clue-search regional gap, for a different reason (training data rather than map data).
  - Label: confirmed (abstract)

- **Huang, J., Huang, J., Liu, Z., Liu, X., Wang, W. and Zhao, J. (2025). VLMs as GeoGuessr Masters: Exceptional Performance, Hidden Biases, and Privacy Risks.** arXiv 2502.11163 (v3; published version in EMNLP 2025 per the ACL Anthology hit, not opened). https://arxiv.org/html/2502.11163v3 (opened 2026-12-17; full text as summarised)
  - Found: FAIRLOCATOR, 1,200 Street View images, 111 cities, 43 countries; city-level accuracy 56.5% for Western group vs 37.4% for Africa group; developed 48.8% vs developing 41.7%; less populous cities 12-17 points lower. "VLMs exhibit higher accuracy when identifying geographic information from images of developed regions".
  - Bears on us: confirms; gives a published regional gap size to compare our clue-search gap against.
  - Label: likely (numbers via summary)

- **Li, L., Yu, R., Hu, Q., Li, B., Deng, M., Zhou, Y. and Jia, X. (2025). From Pixels to Places: A Systematic Benchmark for Evaluating Image Geolocalization Ability in Large Language Models (IMAGEO-Bench).** arXiv 2508.01608. https://arxiv.org/pdf/2508.01608v1 (opened 2026-12-17; full text as summarised)
  - Found: 6,152 street images from 123 countries plus private held-out photos; best city accuracy ~44% (gemini-2.5-pro); models must list visible text as evidence; geographic bias toward high-resource regions.
  - Bears on us: context: confirms text/signage is used as evidence but the paper has no separate OCR ablation.
  - Label: likely

- **Wang, X., Shao, B. and Kim, H. (2025). AI Knows Where You Are: Exposure, Bias, and Inference in Multimodal Geolocation with KoreaGEO.** arXiv 2506.03371. https://arxiv.org/pdf/2506.03371 (opened 2026-12-17; full text as summarised)
  - Found: 1,080 Korean street images; text present raised 20 km accuracy to 35.22% vs 27.86% without; transport signage strongest (40.36%); Latin-script text beat Korean text (41.95% vs 34.43%); rural 13.63% vs urban 37.44%; redacting key text lowered accuracy. "input modality is the dominant factor in multimodal geolocation."
  - Bears on us: method to reuse: the clearest published estimate of what reading text adds; supports an OCR arm (direction 3) and warns that non-Latin scripts read worse.
  - Label: likely (numbers via summary)

- **Bianco, M. J., Eigen, D. and Gormish, M. (2024). Enhancing Worldwide Image Geolocation by Ensembling Satellite-Based Ground-Level Attribute Predictors.** arXiv 2407.13862. https://arxiv.org/pdf/2407.13862v1 (opened 2026-12-17; full text as summarised)
  - Found: Proposes Recall vs Area (RvA): "a novel metric, Recall vs Area (RvA), which measures the accuracy of estimated distributions of locations." Adding population and land-cover priors helps most in rural, under-sampled areas.
  - Bears on us: method to reuse: RvA is the right way to report clue search (candidate area vs whether truth is inside), instead of only "within 10 sites".
  - Label: likely

- **Glistrup, M., Rudinac, S. and Jónsson, B. Þ. (2022). Urban Image Geo-Localization Using Open Data on Public Spaces.** CBMI 2022. https://pure.uva.nl/ws/files/128572739/3549555.3549589.pdf (opened 2026-12-17; full text as summarised)
  - Found: Detects objects in a photo and matches their layout against Amsterdam municipal GIS scenes; true scene in top 10 of 7,436 for 32.61% of queries; ~47% within 10 m in the best neighbourhood, under 3% in the worst.
  - Bears on us: closest published analogue to "how often does an object-clue search narrow to a handful of sites": one well-mapped European city, municipal data not OSM. Our 6% (captions) and 4.5% (CLIP) within 10 sites on Ukraine conflict footage, city-scale, open data, are a different and harder setting.
  - Label: likely

- **Hogan, D. and Van Etten, A. (4 Aug 2022). Deep Geolocation with Satellite Imagery of Ukraine.** In-Q-Tel blog. https://www.iqt.org/library/deep-geolocation-with-satellite-imagery-of-ukraine (opened 2026-12-17; page)
  - Found: Ground-to-satellite matching on Ukraine war photos; in one Kharkiv example the correct pixel was among about three dozen good candidates out of more than a thousand; "the approach shown here cannot substitute for a trained human in pinpointing a photo's origin."
  - Bears on us: context: an earlier "narrow, don't pinpoint" result on the same war, reported as anecdotes rather than a rate.
  - Label: confirmed

### Privacy and misuse of AI geolocation (2025-2026)

- **Yang, R., Mendes, E., Wang, A., Hays, J., Xu, W., Ritter, A. and Das, S. (2026). Do Vision-Language Models Respect Contextual Integrity in Location Disclosure?** ICLR 2026, arXiv 2602.05023. https://www.arxiv.org/pdf/2602.05023 (opened 2026-12-17; full text as summarised)
  - Found: VLM-GEOPRIVACY, 1,200 photos, 14 models; GPT-5 over-discloses 47.6% of the time on direct queries; o3 exposes location in over 97% of iterative chain-of-thought cases. "They often over-disclose in sensitive contexts and are vulnerable to prompt-based attacks."
  - Bears on us: context and a safety rule for us: our geolocate tool is scoped to public event footage; this paper is the evidence for keeping it there and never running it on private people's photos.
  - Label: likely

- **Zhang, X., Wu, Y., Zhang, B., Lin, C., Shen, C., Backes, M. and Zhang, Y. (2025). GEO-Detective: Unveiling Location Privacy Risks in Images with LLM Agents.** arXiv 2511.22441. https://arxiv.org/html/2511.22441v1 (opened 2026-12-17; full text as summarised)
  - Found: Tool-using agent (segmentation, reverse image search) raises country accuracy by over 11.1% vs base models (the abstract's figure; in the tables the gain is 3 to 8 points) and halves "unknown" answers; watermarking was the most effective defence tested.
  - Bears on us: context: agents with external search are where capability is moving; our open, auditable clue search is a transparent counterpart rather than a competitor.
  - Label: likely

### Chronolocation (time from shadows) and reading text

- **Reich, G. and Friesen, G. (22 Aug 2024). Chasing Shadows: Geolocate Images with Bellingcat's Shadow Finder Tool.** Bellingcat. https://bellingcat.com/resources/2024/08/22/shadow-geolocate-geolocation-locate-image-tool-open-source-bellingcat-measure (opened 2026-12-17; full text)
  - Found: Inputs object height, shadow length, date and time; outputs a ring of places where the sun would be at that angle. Caveats: object and shadow roughly perpendicular to camera, level ground, lens distortion; it narrows rather than pinpoints. Released as a Python package (PyPI page reachable here, 200).
  - Bears on us: method to reuse: an open, scriptable solar model; but it needs a human measurement per image, so it cannot run on hundreds of items unattended.
  - Label: confirmed

- **Waters, N. (18 May 2021). Unsure When a Video or Photo was Taken? How to Tell by Measuring the Length of Shadows.** Bellingcat. https://bellingcat.com/resources/2021/05/18/unsure-when-a-video-or-photo-was-taken-how-to-tell-by-measuring-the-length-of-shadows (opened 2026-12-17; full text)
  - Found: SunCalc shadow-ratio method; a controlled photo came out 6 minutes off EXIF; for a conflict video the author treats the answer as about ±15 minutes: "the time established by this shadow calculation should be regarded as relatively rough".
  - Bears on us: confirms that practitioner chronolocation error has only been shown on single examples, not measured on a set.
  - Label: confirmed

- **Bae, I., Legleiter, C. J. and Yager, E. (2025). Sundial: A method for inferring image acquisition time from shadow orientation.** Earth Surface Processes and Landforms 50(12), e70157. https://pubs.usgs.gov/publication/70271686 (opened 2026-12-17; abstract page)
  - Found: Shadow direction plus solar geometry gives capture time; 407 shadow measurements on 16 WorldView and 6 NAIP images, mean error 2.1 ± 3.4 minutes. "the exact time an image was acquired is often unknown".
  - Bears on us: method to reuse: a measured, peer-reviewed chronolocation error, but for overhead images with known north; ground photos lack known heading, which is why OSV-5M (no heading column seen) suits only coarser time tests.
  - Label: confirmed (abstract page)

- **Kargaran, A. H., Nikeghbal, N., Diesner, J., Yvon, F. and Schütze, H. (2026). GlotOCR Bench: OCR Models Still Struggle Beyond a Handful of Unicode Scripts.** arXiv 2604.12978 (ICML 2026 listing seen in search, not opened). https://arxiv.org/pdf/2604.12978 (opened 2026-12-17; full text as summarised)
  - Found: 158 scripts; Latin >75% Acc@5 for all models; mid-resource scripts including Arabic and Cyrillic drop, best 82.7%, Arabic steepest; 148 low-resource scripts best 7.7%; models mostly output a familiar wrong script rather than abstain. "even the strongest frontier models fail to generalize beyond thirty scripts".
  - Bears on us: method to reuse and a warning: Ukrainian (Cyrillic) signage is readable enough to test; Sudanese Arabic signage would read worse and Ethiopic far worse (the summary flagged a table inconsistency for Ethiopic). An OCR arm will widen, not close, the regional gap.
  - Label: likely

### AI-generated and recycled footage in conflict verification (2025-2026)

- **Chandra, N. A., Lee, H., Murtfeldt, R. et al., Etzioni, O. (2025, rev. 2026). Deepfake-Eval-2024: A Multi-Modal In-the-Wild Benchmark of Deepfakes Circulated in 2024.** arXiv 2503.02857. https://arxiv.org/abs/2503.02857 (opened 2026-12-17; abstract)
  - Found: 45 h video, 56.5 h audio, 1,975 images from 88 websites, 52 languages; open detectors' AUC fell ~50% (video), 48% (audio), 45% (image) vs older benchmarks. "we show that these academic benchmarks are out of date and not representative of real-world deepfakes".
  - Bears on us: context: off-the-shelf open detectors are not reliable on real circulating media.
  - Label: confirmed (abstract)

- **Castaneda, O., So-Tang, K. and Gurung, K. (2025). Revisiting Simple Baselines for In-The-Wild Deepfake Detection.** arXiv 2509.04150. https://arxiv.org/pdf/2509.04150 (opened 2026-12-17; full text as summarised)
  - Found: A tuned linear probe on CLIP-type backbones reaches 81% on Deepfake-Eval-2024, near the best commercial detector's 82%. "with better-tuned hyperparameters, this simple approach actually yields much higher performance".
  - Bears on us: method to reuse: same CLIP backbone family our geolocate reader uses; an open detector we could test for false alarms on confirmed-real war footage (direction 4).
  - Label: likely

- **Anlen, S. and Wojciak, Z. (WITNESS) (2025). TRIED: Truly Innovative and Effective AI Detection Benchmark.** arXiv 2504.21489. https://arxiv.org/abs/2504.21489 (opened 2026-12-17; abstract)
  - Found: Proposes judging detectors by real-world impact; notes "limitations of current AI detection tools, which often underperform in real-world scenarios", with frontline and Global Majority exposure.
  - Bears on us: context: sets the frame for a false-alarm audit on real conflict items.
  - Label: confirmed (abstract)

- **BOOM Team (4 Jun 2025). BOOM Misinformation Report May 2025: Operation Sindoor.** BOOM Live. https://www.boomlive.in/boom-research/boom-misinformation-report-may-2025-operation-sindoor-india-pakistan-armed-conflict-28733 (opened 2026-12-17; full text)
  - Found: 101 fact-checks in May 2025, 69 on the India-Pakistan conflict; 13 AI-related; "We found that 64.4 per cent of the total published fact-checks contained old and unrelated claims."
  - Bears on us: context: in a 2025 interstate war, recycled old footage outnumbered AI fakes about five to one in one fact-checker's caseload, so chronolocation (is this footage from now?) matters more than deepfake detection.
  - Label: confirmed

- **Chaudhuri, P. and Higgins, E. (9 May 2025). India-Pakistan Conflict: How a Deepfake Video Made it Mainstream.** Bellingcat. https://www.bellingcat.com/news/rest-of-world/2025/05/09/india-pakistan-conflict-how-a-deepfake-video-made-it-mainstream (opened 2026-12-17; full text)
  - Found: An audio-swapped video of a Pakistani general was debunked by finding the 2024 original press conference and matching microphones, flags and cutaways; mainstream outlets later deleted their reports.
  - Bears on us: context: the decisive check was finding the earlier original (provenance), not an AI detector.
  - Label: confirmed

## Active now (2025-2026)

- **AI-assisted geolocation evaluation by OSINT groups.** Bellingcat ran tests in Jun 2025, Sep 2025 and Oct 2026 and is building agent skills (satellite tiles, OSM comparison). Their sets are small (20-52 photos), mostly non-conflict, and report no regional breakdown or map-completeness effect. Our distinct niche: a larger, conflict-only, open-data benchmark (527 verified items) that measures the map step itself and how it depends on map completeness, with a pre-registered protocol.
- **AI triage of civilian-harm reports.** Bellingcat (Ramalho and Waters, 25 Jun 2026, https://www.bellingcat.com/resources/2026/06/25/how-to-use-ai-to-help-find-civilian-harm-conflict-report-monitor-war-machine-learning-telegram/, opened) ranks Ukraine Telegram posts with XGBoost; text only, Ukraine only, called "a work in progress"; Sudan named as motivation with no results. Distinct for us: not post-ranking, but measuring where verification is physically harder (thin maps, poor-script OCR) and hence where verified records will be sparse.
- **Location-privacy benchmarks.** VLM-GEOPRIVACY (ICLR 2026), GEO-Detective, KoreaGEO: all measure harm to private users. Our angle stays on public event footage and on the opposite question (when does open verification fail), which keeps us clear of privacy misuse.
- **Map coverage measurement.** Overture says per-country places coverage measurements are "in progress"; HeiGIT publishes OSM-vs-Overture source splits. A ground-truth check of Overture places against independently verified points is not something I found published.
- **Multilingual OCR.** GlotOCR Bench (Apr 2026) shows a steep script gap. Nobody I found has tied OCR script failure to geolocation failure in conflict footage.
- **In-the-wild deepfake detection.** Deepfake-Eval-2024 (revised May 2026), simple CLIP baselines, WITNESS TRIED. Missing: false-alarm rates of open detectors on confirmed-real conflict footage, which is what our verified set can measure.

## Where our results sit against this literature

- Our geolocate finding that clue search narrows less in thinly mapped cities is consistent with Herfort et al. 2023 (OSM building completeness 71% Europe & Central Asia vs 30% Sub-Saharan Africa, 9% South Asia) and Overture's note that ML footprints are weakest in the Global South. But those studies measure buildings, and Overture places (our named-place layer) contain no OSM data and have no published per-country completeness. So the literature supports the direction of our result but does not explain it directly. Likely new: measuring narrowing against a per-city map-completeness proxy (not found in my search).
- A caveat for our own result: thin maps can lower recall (true site missing from candidates) while also lowering candidate counts. Published work (Bianco et al. RvA) reports recall against area together; our "within 10 sites" number mixes the two. We should split them before claiming a completeness effect.
- No published rate of "how often a clue search narrows a city to a handful of sites" was found. Closest: Glistrup et al. 2022, 32.6% top-10 of 7,436 scenes in Amsterdam with municipal GIS data; IQT 2022, single Ukraine anecdotes ("about three dozen" candidates). Our 6% and 4.5% within 10 sites on conflict footage with open data are, as far as I found, the first such rate on conflict material (likely new).
- Our CLIP reader (4.5%) vs perfect reader (24.5%) gap matches the literature's message that reading the scene is the bottleneck; KoreaGEO shows text alone adds roughly 7 points at 20 km. An OCR arm is the obvious next reader and is not yet tested in our repo.
- The regional gap we see is also seen in learned geolocators (SenseCity Africa; FAIRLOCATOR 56.5% Western vs 37.4% Africa at city level), for a different cause (training data). Both point the same way: verification capacity is lowest where our gapwatch shows radar was dark (Sudan, Chad). Likely new: putting map-thin, street-view-thin and radar-dark on one ledger.
- Chronolocation: practitioners (CIR, Bellingcat, CJR test) agree it is weaker than geolocation, and published error figures are single examples (6 min, ±15 min) except Sundial's 2.1 ± 3.4 min on overhead images. No measured error rate for ground-photo chronolocation on a set was found (likely new if we test it).
- Fake footage: in 2025 fact-checking caseloads, recycled old footage outnumbered AI fakes (BOOM: 64.4% old/unrelated vs 13 AI-related of 101). This supports prioritising "is it from now?" (chronolocation, provenance) over deepfake detection for our repo.
- Berkeley Protocol and the Bellingcat/GLAN methodology set process standards and explicitly avoid confidence grades; our ground truth therefore has unknown per-item error, and our accuracy numbers are against verified points, not against truth. This should be stated in our results.
- No disagreement with a published result found; the closest tension is that Herfort shows Sub-Saharan Africa better mapped than South Asia and MENA, so "Africa is least mapped" is not something we should claim.

## Candidate directions (new or deeper)

- **1. Does map completeness predict clue-search failure? (per-city covariate from Overture source tags).**
  Question: across the 527 verified Ukraine items, is the true site more often missing from candidates in cities where Overture buildings are mostly ML-derived rather than OSM, or where places density per built-up area is low? Why: turns our "thin maps" observation into a tested claim, and gives a reusable map-trust score for any later study region (e.g. Sudan).
  Data: Overture Maps release 2026-12-16.0, buildings and places themes, s3 bucket overturemaps-us-west-2 (https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/ , 200 at 20:59:11 UTC; release listing 200 at 20:59:20 UTC). Ground truth already in repo (Bellingcat/CIR items). ohsome API and Overpass are blocked here (403), so use Overture source tags only.
  Pre-registerable test: H1: share of items whose true site is inside the candidate set (recall) is at least 10 points lower in the bottom tercile of city OSM-share than the top tercile. Measures: recall and candidate count reported separately (RvA style). Control: same analysis with city population/built-up area as covariate; permutation test shuffling city labels; threshold p < 0.05 one-sided, pre-registered before computing.
  Reuses: geolocate clue search, Overture loader, scoring code. Safety: city-level aggregates only, no item coordinates published. Novelty: likely new (HeiGIT source split exists as a method; tying it to verification failure not found).

- **2. A global "handful-of-sites" rate on open street-view ground truth (OSV-5M).**
  Question: how often does the same clue search, fed by our CLIP clue reader, narrow an image to 10 or fewer sites in its city, by region? Why: no published rate exists; this gives the Europe vs Africa vs South Asia comparison our Ukraine set cannot.
  Data: OSV-5M test split on Hugging Face (https://huggingface.co/datasets/osv5m/osv5m , 200 at 20:59:12 UTC; test.csv read, has country, city, captured_at; licence cc-by-sa-4.0). Overture as in 1.
  Pre-registerable test: H1: the share narrowed to 10 or fewer sites with truth inside is at least 2x higher in World Bank Europe & Central Asia cities than in Sub-Saharan Africa cities. Sample a fixed, pre-declared number of images per region (stratified, seed fixed). Control: random-clue baseline (same number of clues drawn from the city's clue frequency), and street-view density from OSV-5M itself as covariate.
  Reuses: geolocate CLIP reader and clue search; gapwatch region tables. Safety: street-view of public roads; OSV-5M includes creator usernames, which we must not report or aggregate. Novelty: likely new (OSV-5M is used for end-to-end geolocators, not for map-query narrowing).

- **3. Pre-registered text-reading and coarse chronolocation arms.**
  Question (a, OCR): on our 110-photo set, what share has legible text, and does an open OCR model's text, matched to Overture place names, beat the CLIP reader's 4.5% within 10 sites? Question (b, time): on OSV-5M, can an open CLIP reader tell season and day-part (sun up, low sun, night) better than a majority-class guess, scored against captured_at plus solar position from latitude/longitude?
  Why: GlotOCR and KoreaGEO say text is the strongest cue but script-dependent; practitioners and CJR say date is weaker than place, and recycled footage dominates fake caseloads. A coarse, automatic time check is what can scale; ShadowFinder and Sundial need manual measurement per image (ShadowFinder can be used on a small hand-measured subset).
  Data: our 110 photos (in repo); OCR weights from Hugging Face (huggingface.co 200 at 20:59:12 UTC); OSV-5M as above; ShadowFinder package on PyPI (https://pypi.org/simple/shadowfinder/ , 200 at 20:59:12 UTC). Mapillary API (graph.mapillary.com) and Panoramax API (api.panoramax.xyz) are blocked here (proxy 403 at 20:59:11-12 UTC), so no camera-heading data; tests limited to elevation-only time cues.
  Pre-registerable test: (a) H1: OCR+name match puts at least 10% of photos within 10 sites (vs 4.5% CLIP); control: OCR text swapped between photos (should drop to near zero). (b) H1: day-part accuracy at least 15 points above majority class; season accuracy (hemisphere-adjusted) at least 10 points above; control: same model with images flipped/cropped to sky removed. Note that captured_at is device time and may be wrong; report the share of implausible times (sun below horizon on a bright image) as a data-quality number.
  Reuses: geolocate reader framework, Overture places loader. Safety: OCR may read licence plates or names; discard any text that matches a person-name or plate pattern before matching, store only place-name matches. Novelty: OCR-for-geolocation exists (KoreaGEO); OCR on conflict footage with open maps, and measured coarse chronolocation on a large ground-truth set, likely new.

- **4. False-alarm audit: do open AI-fake detectors call confirmed-real war footage fake?**
  Question: run an open CLIP linear-probe detector (as in Castaneda et al. 2025) over stills from the 527 verified items. What share is flagged as AI-generated? Why: CJR found every chatbot called at least one real news photo fake; a false accusation of fakery on real harm footage is itself a harm, and nobody I found has measured it on verified conflict material.
  Data: our verified item stills (in repo); detector weights and Deepfake-Eval-2024 references via Hugging Face (huggingface.co 200 at 20:59:12 UTC; specific detector repos to be fixed in the pre-registration).
  Pre-registerable test: H1: false-alarm rate on verified-real items exceeds 5%. Measure: share flagged at the detector's published threshold; also by footage type (phone video still, drone, CCTV). Control: a matched set of pre-2020 real photos from OSV-5M (before modern generators), to separate "conflict footage looks odd" from "detector is noisy".
  Reuses: geolocate data loaders, CLIP backbone. Safety: aggregate rates only; never label a specific public item as "flagged fake" in public outputs. Novelty: likely new for conflict footage (in-the-wild benchmarks exist: Deepfake-Eval-2024; WITNESS TRIED framing).

## Seen, not read
- GeoSleuth / geo-sleuth agent skill README https://raw.githubusercontent.com/Oldcircle/geo-sleuth/main/README.md (no claim rests on it; Bellingcat compared against "GeoSleuth")
- Bharadwaj et al. (2026) Where Do Vision-Language Models Fail? World Scale Analysis for Image Geolocalization https://arxiv.org/abs/2604.16248v1 (abstract opened, no regional numbers on the page; no claim rests on it)
- Okyere, Lu and Brunn (2025) Evaluating the Quality of Open Building Datasets for Mapping Urban Inequality (Accra, Nairobi, Caracas, Berlin, Houston) https://arxiv.org/abs/2508.12872v1 (abstract opened, no numbers on the page; no claim rests on it)
- Fonte, Patriarca and Duarte (2026) Integrating Microsoft Building Footprints and OpenStreetMap (Coimbra, Portugal) https://isprs-archives.copernicus.org/articles/XLIX-B4-2026/41/2026/isprs-archives-XLIX-B4-2026-41-2026.pdf (opened; single Portuguese site, not used)
- A Global Comparison of Restaurants in OpenStreetMap and Overture Places (forum post) https://community.openstreetmap.org/t/a-global-comparison-of-restaurants-in-openstreetmap-and-overture-places/120475 (opened; full analysis off-site, no regional numbers; no claim rests on it)
- Zhang and Cheng (2025) Evaluation of Geolocation Capabilities of Multimodal Large Language Models and Analysis of Associated Privacy Risks https://arxiv.org/abs/2506.23481v1 (abstract opened: "up to 49%" within 1 km; not used as an entry)
- Yerzhanuly (2025) Deepfake Geography: Detecting AI-Generated Satellite Images https://arxiv.org/abs/2511.17766v1 (abstract opened; single-author, dataset-internal accuracy only; not used)
- Mandal, Leo and Hurley (2025) CONTACT: mapping occupied territory from OSINT text https://arxiv.org/html/2504.13730v1 (opened; 5-article test set, too small to rely on)
- Suárez (2023) How Bellingcat collects, verifies and archives digital evidence of war crimes in Ukraine https://reutersinstitute.politics.ox.ac.uk/news/how-bellingcat-collects-verifies-and-archives-digital-evidence-war-crimes-ukraine (opened; 1,094 incidents on TimeMap at the time; context only)
- Citizen Evidence Lab, Not Everything is Verifiable, But That's OK: Lessons From a Failed Geolocation https://citizenevidence.org/2021/12/10/not-everything-is-verifiable-but-thats-ok-lessons-from-a-failed-geolocation/ (redirect loop, not read)
- Paved or unpaved? Road surface dataset from Mapillary https://arxiv.org/html/2410.19874v1 (not read)
- KSTRV1 central Kurdish scene text dataset https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12151206/ (not read)

## Reachability log
| UTC time | URL | result |
|---|---|---|
| 2026-12-17 20:59:11 | https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/ | 200 |
| 2026-12-17 20:59:11 | https://graph.mapillary.com/ | proxy 403 (CONNECT refused; blocked) |
| 2026-12-17 20:59:12 | https://api.panoramax.xyz/api | proxy 403 (blocked) |
| 2026-12-17 20:59:12 | https://commons.wikimedia.org/w/api.php (geosearch) | proxy 403 (blocked) |
| 2026-12-17 20:59:12 | https://huggingface.co/datasets/osv5m/osv5m | 200 |
| 2026-12-17 20:59:12 | https://ukraine.bellingcat.com/ | proxy 403 (blocked) |
| 2026-12-17 20:59:12 | https://api.ohsome.org/v1/metadata | proxy 403 (blocked) |
| 2026-12-17 20:59:12 | https://pypi.org/simple/shadowfinder/ | 200 |
| 2026-12-17 20:59:12 | https://overpass-api.de/api/status | proxy 403 (blocked) |
| 2026-12-17 20:59:12 | https://docs.overturemaps.org/ | proxy 403 via curl (blocked for scripts; the pages were readable through the web fetch tool) |
| 2026-12-17 20:59:19 | https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/ | proxy 403 (blocked) |
| 2026-12-17 20:59:20 | https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/?list-type=2&prefix=release/&delimiter=/ | 200 (latest release 2026-12-16.0) |
| 2026-12-17 20:59:20 | https://huggingface.co/datasets/wangxiaonan-hf/KoreaGEO | 200 |
| 2026-12-17 21:00:55 | https://huggingface.co/datasets/osv5m/osv5m/resolve/main/test.csv (first 1.5 kB, saved) | 200 (header read) |
