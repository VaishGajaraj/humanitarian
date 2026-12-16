# Who decides what Earth observation may see: an access ledger

The restrictions below are the record. `results/` holds the first measured counterfactual: what Europe's free archives still saw over a box around Iran and the Gulf (44 to 63.5 E, 25 to 39.8 N) while Planet withheld the region, March to April 2026, against the same months of 2025. Microsoft Planetary Computer item counts: Sentinel-1 RTC 1,176 (2025) and 1,439 (2026), Sentinel-2 L2A 10,014 and 10,117, with images on all 61 days both years [confirmed for this archive and box; item counts, not area covered]. Rerun with `python3 scripts/stac_count.py sentinel-1-rtc 44 25 63.5 39.8 2026-03-01T00:00:00Z 2026-04-30T23:59:59Z`.

Two more rows measured the same way (16 December 2026), each against the same weeks a year earlier and a control box. Counts are Planetary Computer items and distinct image days, read that day; "clear" means the item's own cloud cover was under 20%.

- **Gaza, 22 October to 31 December (row 5).** Box 34.2 to 34.6 E, 31.2 to 31.6 N; control a box of the same size on Egypt's coast near Alexandria (29.7 to 30.1 E, 31.0 to 31.4 N). Sentinel-1 had images on 24 days in 2022 and 24 in 2023 (control 18 and 16). Sentinel-2 had images on 14 days both years, and clear images on 8 and 9 days (control 7 and 7). Landsat had clear images on 13 days both years (control 13 and 15). The free record of Gaza did not change while Planet held back its own [confirmed for this archive and box].
- **Ukraine, 7 to 12 March 2025 (row 9).** Box 22.1 to 40.2 E, 44.4 to 52.4 N, which also takes in parts of its neighbours; control a box over Poland (14.1 to 24.2 E, 49.0 to 54.9 N). Sentinel-1 had images on all 6 days, 65 items, against 65 in the week before and 64 in the same days of 2024 (Poland 34, 35 and 38). Sentinel-2 and Landsat show the same flat pattern (414, 529 and 420 Sentinel-2 items) [confirmed for this archive and box].

What this shows and does not show. Free coverage did not drop when commercial access was cut, in either case, so the cuts took away resolution and speed, not the whole view [likely]. A 10 m pixel cannot show what a 0.5 m one does, so these counts say nothing about whether the free images were enough for any particular use. Results: `results/gaza_box_oct_dec_2022_2023.jsonl` and `results/ukraine_box_mar_2024_2025.jsonl`; `scripts/stac_count.py` now takes an optional cloud ceiling as an eighth argument.

Compiled 2026-12-16. Every row below comes from a page fetched on that day (some were served from the fetch tool's stored copy, as noted in Sources). Quotes are copied from the fetched text and are under 25 words. Where a page could not be read, it is listed under Unreachable and nothing from it is used.

Labels:
- **confirmed**: the primary text (law, regulation, agency page, company press release) was read, or the company's own words are quoted by a reputable outlet and not disputed.
- **likely**: one reputable outlet reports it, quoting people or documents, without a primary text read here.
- **unverified**: an aggregator, a leak whose authenticity is not established, or reports that conflict.

## 1. The ledger

| # | Date | Actor | What was restricted, delayed or deprioritised | Short quote | Source | Label |
|---|------|-------|-----------------------------------------------|-------------|--------|-------|
| 1 | 1996 (NDAA for FY1997, Sec. 1064, Public Law 104-201) | US Congress (Kyl-Bingaman Amendment) | US licences to collect or disseminate imagery of Israel, and federal declassification of such imagery, allowed only if no more detailed than what commercial sources sell. | "only if such imagery is no more detailed or precise than satellite imagery" | https://irp.fas.org/congress/1996_cr/h960730r.htm | confirmed |
| 2 | 2018-10-15 (83 FR 51929, cited in the 2020 rule) | NOAA / Commerce | Israel threshold stood at 2 m resolution when the 2020 licensing rule was written. | "the latest notice set the threshold at 2 meters" (fetch summary of rule text) | https://www.govinfo.gov/content/pkg/FR-2020-05-20/html/2020-10703.htm | confirmed |
| 3 | 2020-07-21 | NOAA Commercial Remote Sensing Regulatory Affairs | Israel limit loosened from 2.0 m to 0.4 m GSD, for new and archived data. | "The Department has therefore changed the existing resolution limit of 2.0 m GSD to 0.4 m GSD." | https://www.federalregister.gov/documents/2020/07/21/2020-15770/notice-of-findings-regarding-commercial-availability-of-non-us-satellite-imagery-with-respect-to ; https://www.space.commerce.gov/?p=3951 | confirmed |
| 3a | 2023 (NPR, undated page, late 2023) | Scope of item 3 | NPR reports the limit also covers "Israeli-occupied Palestinian territories such as Gaza". The Federal Register notice itself does not mention the territories. | "Israeli-occupied Palestinian territories such as Gaza" | https://www.npr.org/2023/11/16/1212889717/satellite-images-us-israel-gaza | likely (scope not stated in the notice read) |
| 4 | 2020-05-20 rule, effective 2020-07-20 (15 CFR part 960) | Commerce, on a determination by the Secretary of Defense or State | "Shutter control": Tier 2/3 licensees must obey limited-operations directives that temporarily limit collection and/or dissemination. No fixed duration in 960.9. Separate "temporary conditions" last at most three years absent a Secretarial request. | "require licensees to temporarily limit data collection and/or dissemination" | https://www.law.cornell.edu/cfr/text/15/960.9 ; https://www.federalregister.gov/documents/2020/05/20/2020-10703/licensing-of-private-remote-sensing-space-systems | confirmed |
| 4a | 2023-11-08 and 2026-05-11 | NOAA (statement); CJR | Shutter control has never been formally used. CJR attributes to the 2020 update a limit to the "smallest area and for the shortest period necessary"; I did not find that phrase in the parts of the rule I could read. | NOAA "not considering additional restrictions" | https://defenseone.com/technology/2023/11/us-says-it-wont-tell-space-imagery-companies-stop-showing-gaza-photos/391851 ; https://cjr.org/feature/blind-spots-satellite-osint-open-source-middle-east-iran-blackout-planet-labs-vantor-maxar.php | confirmed (never invoked, per NOAA and CJR); phrase unverified |
| 5 | 2023-10-22 onward | Planet Labs (also Maxar delays) | No access to Planet's 0.50 m imagery of Gaza from 22 Oct; no low/medium-res imagery of northern Gaza 30 Oct to 1 Nov; parts obscured or removed; detailed images released on delay. Planet called these standard protocols. | "standard operating protocols for our product that are not in any way specific to this region or event" | https://www.semafor.com/article/11/05/2023/satellite-companies-are-restricting-gaza-images | likely (Semafor reporting plus Planet's own words) |
| 6 | 2023-01-26 | US Treasury (OFAC) | Sanctions on Spacety China, its Luxembourg arm and Russian imagery firm Terra Tech for SAR imagery of Ukraine ordered for Wagner; AO BARL for sharing foreign high-res imagery with Russia's military. | "These images were gathered in order to enable Wagner combat operations in Ukraine." | https://home.treasury.gov/news/press-releases/jy1220 | confirmed |
| 7 | 2024-05-01 | Ukraine Ministry of Defence (Deputy Minister Kateryna Chernohorenko) | Memorandum with unnamed imaging companies limiting distribution of imagery of Ukraine so Russia cannot use it. | "In times of war, we must minimize the risks of the enemy using images of Ukraine." | https://kyivindependent.com/ukraine-working-to-limit-satellite-imaging-of-ukrainian-territory | likely (ministry quoted; memorandum text not public) |
| 8 | 2024-07-08 | ICEYE with Ukraine MoD | ICEYE commits that Ukraine-related imagery is not shared with hostile countries or entities. | "not shared in any circumstance with hostile countries or entities" | https://www.iceye.com/press/press-releases/iceye-strengthens-cooperation-with-the-ministry-of-defense-of-ukraine | confirmed |
| 9 | 2025-03-07 to about 2025-03-12 | NGA (US government decision), Maxar as GEGD prime | Ukrainian accounts in the Global Enhanced GEOINT Delivery portal suspended; reported restored by 12 March. | "The U.S. government has decided to temporarily suspend Ukrainian accounts in GEGD" (Maxar) | https://breakingdefense.com/2025/03/nga-suspends-ukraines-access-to-commercial-satellite-imagery ; https://kyivindependent.com/nobot/maxar-technologies-restores-ukraines-access-to-high-resolution-satellite-imagery ; https://www.pravda.com.ua/eng/news/2025/03/12/7502459 | confirmed (suspension); likely (restoration date, reported from unnamed users) |
| 10 | 2025-04-17 | US State Department (spokesperson Tammy Bruce) | Accused China's Chang Guang Satellite Technology of supplying imagery that supports Houthi attacks; no Chinese restriction followed in the record I read. | "directly supporting Iran-backed Houthi terrorist attacks on US interests" | https://www.thenationalnews.com/news/us/2025/04/17/china-houthis-yemen-satellite-images | likely |
| 11 | 2026-03-06 | Planet Labs | Four-day (96-hour) hold on new imagery of Gulf States, Iraq, Kuwait and adjacent conflict zones, after the war began 28 Feb 2026. | "all new imagery collected over the Gulf States, Iraq, Kuwait, and adjacent conflict zones" | https://cjr.org/feature/blind-spots-satellite-osint-open-source-middle-east-iran-blackout-planet-labs-vantor-maxar.php | confirmed (company text quoted by CJR, Al-Monitor, CBS) |
| 12 | 2026-03-09/10 | Planet Labs | Hold extended to 14 days and widened to all of Iran and nearby allied bases. | "all of Iran and nearby allied bases, in addition to the Gulf States and existing conflict zones" | https://www.al-monitor.com/index%2Ephp/originals/2026/03/us-satellite-firm-extends-middle-east-image-delay ; https://www.cbsnews.com/news/iran-war-satellite-companies-curb-access-mideast-imagery | confirmed |
| 13 | March 2026 onward | Vantor (formerly Maxar) | "Enhanced access controls" over parts of the Middle East: limits on who can task or buy archive over areas where US/NATO forces operate; Vantor says no government mandated it. | "These decisions are not mandated by any government, military organisation, or third party." | https://www.al-monitor.com/index%2Ephp/originals/2026/03/us-satellite-firm-extends-middle-east-image-delay ; https://www.cbsnews.com/news/iran-war-satellite-companies-curb-access-mideast-imagery | confirmed (company statement) |
| 14 | 2026-03-24 (report) | US Space Force (per leak) | Written guidance to commercial operators on wording to avoid when describing Middle East damage (e.g. "target destroyed"). | "almost everyone makes the vast majority of their revenue from government contracts in this industry" (source to reporter) | https://www.ibtimes.co.uk/leaked-space-force-document-satellite-imagery-iran-1787973 | unverified (leak, authenticity not confirmed) |
| 15 | 2026-04-04 (email), retroactive to 8/9 March | Planet Labs, at US government request | Indefinite withhold of imagery of Iran, Iraq, Israel, Lebanon and the Gulf States; "managed access" case by case. US government and some others kept unrestricted access. | "the U.S. government has requested all satellite imagery providers voluntarily implement an indefinite withhold of imagery" | https://cjr.org/feature/blind-spots-satellite-osint-open-source-middle-east-iran-blackout-planet-labs-vantor-maxar.php ; https://aljazeera.com/news/2026/4/5/us-satellite-firm-planet-labs-announces-blackout-on-war-on-iran-images ; https://www.bloomberg.com/graphics/2026-satellite-imagery-restrictions-iran/ | confirmed (Planet's email, quoted by several outlets); the government request itself is known only through Planet |
| 15a | 2026-05-20 (SatNews, via aggregator) | Pentagon / NOAA | Claim that the blackout was enforced through NOAA "shutter control". This conflicts with CJR (11 May 2026), which says the authority has never been formally invoked. | "Pentagon's shutter control blocks public battle-damage assessments" | https://www.pulse.bot/spacetech/news/pentagon-enforces-commercial-satellite-blackout-over-middle-east-war-zone-e91e607b-f68d-45cc-9c7a-5eb3e03c9469/ | unverified (aggregator; contradicted) |
| 15b | Status through late 2026 | Planet Labs | A Via Satellite opinion piece (undated page, URL dated 2026-10-22) says the withhold was still running. A SatNews headline of 2026-07-05 says Planet "restores" Middle East imagery; that page could not be read. The Defense Post (2026-11-30) reports restrictions also reached Gaza and southern Lebanon and that the House Intelligence Committee asked for a plan to regulate firms that work with the government. | "That policy is still running." | https://www.satellitetoday.com/opinion/2026/10/22/the-question-gulf-buyers-are-now-asking-who-can-switch-this-off/ ; https://thedefensepost.com/2026/11/30/us-restricts-mideast-satellite-imagery/ | unverified (end date in conflict) |
| 16 | 2013-07-12 | European Commission (Delegated Reg. 1159/2013) | Copernicus (then GMES) data dissemination can be restricted for EU/Member State security; criteria include resolution (2.5 m or finer), time between acquisition and release, armed conflict in the area. Member States can request restrictions. | "presents an unacceptable degree of risk to the security interests of the Union or its Member States" | https://eur-lex.europa.eu/eli/reg_del/2013/1159/oj/eng | confirmed (rule); no use of it found |
| 17 | 2021-12-23 (anomaly), 2022-08-03 (end of mission) | ESA / European Commission | Sentinel-1B lost; Sentinel-1A plan adjusted to fill gaps. | "adjusting the Sentinel-1A observation plan" | https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Mission_ends_for_Copernicus_Sentinel-1B_satellite | confirmed |
| 18 | November 2022 (slides) | ESA Sentinel-1 mission management (Miranda, Potin, Martino) | After 1B loss, the remaining capacity was allocated with priority to Copernicus Services and participating states. | "Giving priority to Copernicus Services and Participating States to the Copernicus programme" | https://eo4society.esa.int/training_uploads/LTC2022/1_Monday/MissionStatus/Sentinel-1_mission_status_and_evolution-S1-NG.pdf | confirmed |
| 18b | 25 May 2022 (Living Planet Symposium talk) | ESA Sentinel-1 mission management (Potin) | Sentinel-1A plan adjusted only outside Europe; the named additions were tectonic areas and priority volcanoes, Antarctic ice sheets and small targets worldwide, with about 9% of the tectonic mask still uncovered. No humanitarian or conflict category is named. | "in Europe all potential Sentinel-1A passes are already part of the standard plan"; "Tectonic areas and priority volcanoes, in South America, Africa and New Zealand"; "Remaining gaps on tectonic mask (~ 9%)" | https://earth.esa.int/living-planet-symposium-2022-presentations/25.05.Wednesday/Bangkok/1330-1510/01_Potin.pdf | confirmed |
| 18a | Standing policy | ESA observation scenario | Even in normal times, Copernicus services and ESA/EU member states come first; others are served best-effort. | "on a best effort basis and with lower priority" | https://sentinels.copernicus.eu/copernicus/sentinel-1/observation-scenario | confirmed |
| 19 | 2025-03-26 (data opening), commissioning to May 2025 | ESA | Sentinel-1C data opened to users; scenario "close to the nominal one". 1D data opened 2026-04-17, flying one day behind 1C. | "the Sentinel-1C observation scenario is close to the nominal one" | https://sentinels.copernicus.eu/-/sentinel-1c-user-data-opening ; https://sentinels.copernicus.eu/-/sentinel-1d-user-data-opening-from-17-april-2026 | confirmed |
| 20 | 2026 releases | NASA / ASF DAAC; ISRO for S-band | NISAR L-band: beta products 2026-02-27, provisional public release 2026-07-20 (acquisitions from 2026-06-17), validated from 2026-11-06. S-band via ISRO's Bhoonidhi. Permanent gap 2026-07-27 to 2026-08-10. NASA policy: no exclusive access. | "There will be no period of exclusive access to NASA Earth science data." | https://nisar-docs.asf.alaska.edu/availability-overview/ ; https://asf.alaska.edu/notices/nisar-l-band-data-now-publicly-available/ ; https://www.earthdata.nasa.gov/data-and-information-policy | confirmed |
| 21 | 2007 (act), 2008 (ordinance) | Germany (SatDSiG; BAFA decides) | Every first release of data from German "high-grade" systems passes a metadata sensitivity check; sensitive orders need a permit. | Only "a minor share of permit requests are refused" (fetch summary, not verbatim) | https://www.nesdis.noaa.gov/s3/2021-12/ACCRES_21-2_German_SatDSiG.pdf | confirmed (law exists); no numbers published in that source |
| 22 | 2021-02-15 | India, Department of Science and Technology | Geospatial guidelines: data finer than 1 m horizontal may be created only by Indian entities; foreign firms may license it only to serve customers in India; prior approval removed. | "On-site spatial accuracy shall be one meter for horizontal" | https://dst.gov.in/sites/default/files/Final%20Approved%20Guidelines%20on%20Geospatial%20Data.pdf | confirmed |
| 23 | 2023 (Indian Space Policy 2023) | India (ISRO, IN-SPACe) | 5 m and coarser free and open; finer free only to government; dissemination at 30 cm or finer needs IN-SPACe authorisation. | "IN-SPACe authorisation is required for dissemination of satellite based remote sensing data of high resolution" | https://www.isro.gov.in/media_isro/pdf/IndianSpacePolicy2023.pdf | confirmed |
| 24 | 2013-10-18 | Russia (Roscosmos adviser Valery Zaichko) | Russian civil imagery could not be distributed finer than 0.5 m; Roscosmos sought to lift it. | "We are for the lifting of all restrictions, because it constrains us." | https://un-spider.org/es/node/6997 | likely |
| 25 | 2014-12-19 | Russian government | Earth-sensing data from civil satellites no longer state secrets. | "are no longer considered state secrets" | https://www.globalsecurity.org/space/library/news/2014/space-141219-sputnik02.htm | likely |
| 26 | 2026-06-28 / 2026-07-07 | Roscosmos | State buyers must vet private satellites for dependence on foreign components and data protection; foreign sources only if Russian sources cannot supply. | "level of technological independence from foreign technologies" | https://www1.ru/news/2026/06/28/kosmos-bez-cuzix-detalei-roskosmos-meniaet-pravila-pokupki-snimkov-zemli.amp.html ; https://logos-pres.md/en/news/roscosmos-will-sell-satellite-images/ | likely |
| 27 | 2026-05-19 | China, Cyberspace Administration of Hainan | First completed security assessment for export of commercial remote sensing data; data described as a national-security asset. No rule name or threshold given. | "a strategic asset linked to national security" | https://news.cgtn.com/news/2026-05-19/China-completes-first-remote-sensing-data-export-security-review-1NgBskkZVYY/p.html | likely (state media) |
| 28 | 2022-04-20 | Google | Google blurs some military facilities in some countries at government request; denied having changed blurring over Russia. | "blurring changes" (Google press office, via PolitiFact) | https://politifact.com/factchecks/2022/apr/20/facebook-posts/google-maps-did-not-change-blurring-settings-revea/ | likely |
| 29 | August 2026 (per FAS, 2026-09-22) | Google, South Korea | Google reportedly agreed to blur South Korean military sites (incl. historical imagery) to gain map-data approval; France and Belgium earlier requested blurring. | "offering to blur South Korean sites" | https://fas.org/publication/excessive-military-secrecy-on-google-earth/ | likely |

Not found in what I could read: any specific Planet restriction policy on Ukraine imagery in 2022 (the only Planet Ukraine page read, a 2022-08-18 press release, describes heritage mapping, not a restriction). Japan's 2016 Remote Sensing Act could not be read (see Unreachable).

## 2. What the record shows

1. **Formal law is old and narrow; the binding cuts are informal.** The only country-specific statutory limit in US law is Kyl-Bingaman (1996), and it was loosened to 0.4 m in 2020 because foreign sellers had overtaken it. Shutter control has existed since the licensing regime began and, per NOAA in 2023 and CJR in 2026, was never formally invoked. Yet the largest restriction on record, Planet's 2026 Middle East withhold, happened anyway, by a government "request" to a company whose biggest customer is the government. Vantor says it acted on its own policy. Either way, the decision left no Federal Register trace, no stated end date, and no public map of the area.

2. **The pattern is asymmetric access, not a blackout.** In Gaza 2023 and the Middle East 2026, the public and press lost access or got it late, while governments (and per Bloomberg, unnamed foreign governments and some commercial users) kept it. In Ukraine 2025 a government buyer cut off an ally's access for a week. "Restriction" in this record mostly means re-ranking who sees what, and when.

3. **Open public missions restrict by priority, not by rule.** Copernicus has a written security-restriction regulation (1159/2013) that I found no use of. What actually shaped coverage was capacity: when Sentinel-1B died, ESA gave the remaining radar time to Copernicus services and participating states, and "other" users were already best-effort. That is an allocation rule, not censorship, but its effect on non-European regions can look the same. NASA's NISAR policy is the cleanest "no exclusive access" commitment in the record; its gaps so far are technical (a two-week instrument gap) and staged releases.

4. **Restrictions leak.** Commercial supply is global. The 2020 Israel change was triggered by foreign availability; in 2026 Kevin O'Connell (former Office of Space Commerce director) said Chinese providers quickly offered images of the same places, and Middlebury's team was evaluating Chinese firms. The US response to Chinese sellers has been sanctions and public accusation (Spacety 2023, Chang Guang 2025) rather than any Chinese restriction I could document.

5. **Other states regulate by resolution threshold and nationality.** India (1 m for mapping, 30 cm for satellite dissemination, 5 m for free-and-open), Germany (sensitivity check on every first sale), Russia (historic 0.5 m distribution limit, 2026 rules favouring domestic satellites), China (export security review, 2026). These are ex-ante rules, in contrast to the US's ex-post, case-by-case practice in wartime.

## 3. What an open-data project can measure

The test in each case is the same: count what a public catalogue holds for a place before and after a policy date, against a control place and a control period.

- **Sentinel-1 priority after 1B (item 18).** Count Sentinel-1 scenes per country per quarter from 2019 to now, split by Copernicus participating states vs everyone else. The prediction from ESA's own slide: participating states keep coverage after Dec 2021, others drop, and the gap closes after 2025-03-26 (1C) and 2026-04-17 (1D). (This repo's `gapwatch` ledger already does this per country-quarter; its earlier results are the project's own and were not re-checked for this note.)
- **NISAR as a control.** NISAR's L-band catalogue is public and has no exclusive-access period. Once validated data cover a full year, compare NISAR acquisitions over the 2026 Middle East withhold area with acquisitions over matched areas. A drop in NISAR would point to tasking, not to a commercial decision.
- **Planet withhold (items 11-15).** Planet's Data API has a stats endpoint that returns item counts by date interval for a filter, which would show whether items over the withheld area stop appearing after 8/9 March 2026 relative to a control area. It needs an API key, so it is not a fully public catalogue; results would depend on what an ordinary account can see, which is itself the thing being measured.
- **Gaza 2023 (item 5).** Same design with Planet counts, 22 Oct 2023 as the break date, and a non-conflict control area in the same latitude band.
- **Kyl-Bingaman (items 1-3).** Resolution is not visible in scene counts. The testable claim is the 2020 finding itself: count sub-0.5 m scenes of Israel offered in non-US public catalogues before July 2020. That needs commercial catalogue access and is the weakest of these tests.
- **Copernicus security rule (item 16).** If it had ever been used for Sentinel data, it would show up as missing products in an otherwise regular acquisition plan. ESA publishes the planned acquisition segments as KML; comparing planned segments with delivered products for a conflict area is a direct test.

**Which catalogues are publicly queryable (as read here):**
- Copernicus Data Space Ecosystem, OData at `https://catalogue.dataspace.copernicus.eu/odata/v1/Products`, with date and geography filters. The documentation page read does not say whether search needs a login; its examples send none.
- ASF (Sentinel-1, NISAR), `https://api.daac.asf.alaska.edu`; the docs say download needs an Earthdata Login, and do not say search does.
- NASA Earthdata Search / CMR for NISAR (named on the NASA and ASF pages).
- ISRO Bhoonidhi for NISAR S-band (named on the ASF NISAR docs page).
- Planet Data API (stats and item search): examples send an API key.
- Maxar/Vantor Discovery STAC at `https://api.maxar.com/discovery/v1`: the page read does not say whether a key is needed.
- ESA's Sentinel-1 observation plan KML files (named on the observation-scenario and Sentinel-1C/1D pages).

## Sources

All read on 2026-12-16 through the web fetch tool. Some answers came from the tool's stored copy of the page.

- https://irp.fas.org/congress/1996_cr/h960730r.htm
- https://www.federalregister.gov/documents/2020/07/21/2020-15770/notice-of-findings-regarding-commercial-availability-of-non-us-satellite-imagery-with-respect-to
- https://www.space.commerce.gov/?p=3951
- https://www.npr.org/2023/11/16/1212889717/satellite-images-us-israel-gaza
- https://www.law.cornell.edu/cfr/text/15/960.9
- https://www.govinfo.gov/content/pkg/FR-2020-05-20/html/2020-10703.htm (through the fetch tool; partly read)
- https://www.federalregister.gov/documents/2020/05/20/2020-10703/licensing-of-private-remote-sensing-space-systems (partly read)
- https://defenseone.com/technology/2023/11/us-says-it-wont-tell-space-imagery-companies-stop-showing-gaza-photos/391851
- https://www.semafor.com/article/11/05/2023/satellite-companies-are-restricting-gaza-images
- https://home.treasury.gov/news/press-releases/jy1220
- https://kyivindependent.com/ukraine-working-to-limit-satellite-imaging-of-ukrainian-territory
- https://www.iceye.com/press/press-releases/iceye-strengthens-cooperation-with-the-ministry-of-defense-of-ukraine
- https://breakingdefense.com/2025/03/nga-suspends-ukraines-access-to-commercial-satellite-imagery
- https://kyivindependent.com/nobot/maxar-technologies-restores-ukraines-access-to-high-resolution-satellite-imagery
- https://www.pravda.com.ua/eng/news/2025/03/12/7502459
- https://www.thenationalnews.com/news/us/2025/04/17/china-houthis-yemen-satellite-images
- https://www.al-monitor.com/index%2Ephp/originals/2026/03/us-satellite-firm-extends-middle-east-image-delay
- https://www.cbsnews.com/news/iran-war-satellite-companies-curb-access-mideast-imagery
- https://aljazeera.com/news/2026/4/5/us-satellite-firm-planet-labs-announces-blackout-on-war-on-iran-images
- https://www.bloomberg.com/graphics/2026-satellite-imagery-restrictions-iran/
- https://cjr.org/feature/blind-spots-satellite-osint-open-source-middle-east-iran-blackout-planet-labs-vantor-maxar.php
- https://www.ibtimes.co.uk/leaked-space-force-document-satellite-imagery-iran-1787973
- https://www.pulse.bot/spacetech/news/pentagon-enforces-commercial-satellite-blackout-over-middle-east-war-zone-e91e607b-f68d-45cc-9c7a-5eb3e03c9469/
- https://www.satellitetoday.com/opinion/2026/10/22/the-question-gulf-buyers-are-now-asking-who-can-switch-this-off/
- https://thedefensepost.com/2026/11/30/us-restricts-mideast-satellite-imagery/
- https://eur-lex.europa.eu/eli/reg_del/2013/1159/oj/eng
- https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Mission_ends_for_Copernicus_Sentinel-1B_satellite
- https://sentinels.copernicus.eu/documents/247904/4742744/Sentinel-1-Mission_Status_Report_417-Period-8-21-Nov_2022.pdf
- https://eo4society.esa.int/training_uploads/LTC2022/1_Monday/MissionStatus/Sentinel-1_mission_status_and_evolution-S1-NG.pdf
- https://sentinels.copernicus.eu/copernicus/sentinel-1/observation-scenario
- https://sentinels.copernicus.eu/-/sentinel-1c-user-data-opening
- https://sentinels.copernicus.eu/-/sentinel-1d-user-data-opening-from-17-april-2026
- https://nisar-docs.asf.alaska.edu/availability-overview/
- https://asf.alaska.edu/notices/nisar-l-band-data-now-publicly-available/
- https://www.earthdata.nasa.gov/data/platforms/space-based-platforms/nisar
- https://www.earthdata.nasa.gov/data-and-information-policy
- https://www.nesdis.noaa.gov/s3/2021-12/ACCRES_21-2_German_SatDSiG.pdf
- https://dst.gov.in/sites/default/files/Final%20Approved%20Guidelines%20on%20Geospatial%20Data.pdf
- https://www.isro.gov.in/media_isro/pdf/IndianSpacePolicy2023.pdf
- https://un-spider.org/es/node/6997
- https://www.globalsecurity.org/space/library/news/2014/space-141219-sputnik02.htm
- https://www1.ru/news/2026/06/28/kosmos-bez-cuzix-detalei-roskosmos-meniaet-pravila-pokupki-snimkov-zemli.amp.html
- https://logos-pres.md/en/news/roscosmos-will-sell-satellite-images/
- https://news.cgtn.com/news/2026-05-19/China-completes-first-remote-sensing-data-export-security-review-1NgBskkZVYY/p.html
- https://uscc.gov/sites/default/files/2024-12/Chinas_Remote_Sensing.pdf (first 100,000 characters; no Chinese restriction found there)
- https://politifact.com/factchecks/2022/apr/20/facebook-posts/google-maps-did-not-change-blurring-settings-revea/
- https://fas.org/publication/excessive-military-secrecy-on-google-earth/
- https://www.businesswire.com/news/home/20220818005183/en
- https://documentation.dataspace.copernicus.eu/APIs/OData.html
- https://docs.asf.alaska.edu/api/basics/
- https://docs.planet.com/develop/apis/data/item-search/
- https://developers.maxar.com/docs/discovery/guides/discovery-guide

## Unreachable

- https://www.space.com/space-exploration/satellites/it-probably-will-start-a-precedent-why-satellite-companys-withholding-of-iran-imagery-has-this-expert-worried/amp/ (site error)
- https://www.pravda.com.ua/eng/news/2024/05/01/7453834/ (site error; Kyiv Independent used instead)
- https://www1.ru/en/news/2026/06/28/kosmos-bez-cuzix-detalei-roskosmos-meniaet-pravila-pokupki-snimkov-zemli.html (site error; Russian AMP version read instead)
- https://satnews.com/2026/05/20/pentagon-enforces-commercial-satellite-blackout-over-middle-east-war-zone/ (redirect loop)
- https://satnews.com/2026/07/05/breaking-orbital-silence-planet-labs-restores-strategic-middle-east-imagery-pipelines/ (redirect loop; so whether Planet restored access in July 2026 is unresolved)
- https://www.japaneselawtranslation.go.jp/en/laws/view/4344/en and its .txt download (site serves only a "start from the home page" notice; Japan's Remote Sensing Act not read)
- https://www.govinfo.gov/content/pkg/FR-2020-05-20/html/2020-10703.htm by direct download from the shell (host blocked by this session's network settings; it was read through the fetch tool instead)
