# Novelty check: radar documentation of burned villages in Sudan

Date: 15 December 2026. Research only: nothing here was sent to anyone.

Claim labels used below: **confirmed** (read in the primary source), **likely** (strong
inference from several sources), **unverified** (not checked at the source).

## Verdict

Documenting burned villages in Sudan is **not new**. At least four groups do it well and
publish regularly. Using **radar** for it in rural Sudan **is new**: every rural Sudan
burning study found uses optical imagery and thermal fire detections, and the only radar
work on Sudan found is about Khartoum city.

So the angle passes the novelty bar only in a narrower form. A new tracker of burned
villages would duplicate Yale HRL and CIR. A study that answers "can free radar see a
burned village in rural Sudan, including in the rainy season when optical sensors are
blind?" would be new, and it would be useful to those same monitors.

## 1. Who already documents village burning in Sudan

| Group | What they publish | Sensors | Radar? |
|---|---|---|---|
| Yale Humanitarian Research Lab (Sudan Conflict Observatory) | Reports on razed communities around El Fasher, mass graves, starvation sieges | NASA FIRMS (VIIRS, MODIS), Planet, Airbus, Vantor VHR, Sentinel-2 NDVI, Dynamic World, CHIRPS | No (confirmed for the 10 Mar 2026 razing report) |
| Centre for Information Resilience, Sudan Witness | Fire map of burned settlements since Apr 2023 (235+ fires in towns and villages by Jun 2024), regional reports incl. South Kordofan (Apr 2026) | NASA heat detections, Planet burn scars, verified social media | No (confirmed for the Kordofan report; methodology page did not load) |
| Khthon | OSINT/SATINT NGO focused on mass graves; one Sudan piece (Suakin, Dec 2026) | Maxar, Planet, Sentinel optical time series, HUMINT, GIS, ML triage | Not mentioned on its site (confirmed) |
| UNOSAT | Damage assessments, incl. a cultural heritage sector report (Dec 2025) | Optical VHR (WorldView, GeoEye, Pléiades) | No (confirmed for that report) |
| Amnesty, HRW, Bellingcat, Radio Dabanga | Investigations into El Fasher, El Obeid, Darfur | Mostly testimony plus optical imagery | Not seen (likely none) |
| George Mason University (Atwal, Pfoser, Rothbart) | Near-real-time conflict fire detection, 5 Sudan case studies incl. villages around El Fasher | PlanetScope only; code on GitHub | No (confirmed). Paper names cloud cover as a limit and SAR as the alternative |

Sources:
- Yale HRL razing report (10 Mar 2026): https://ysph.yale.edu/download-file/f2198498-1b4e-4e83-8abb-56055b36b73e/
- Yale HRL, nine arson attacks west of El Fasher (16 Apr 2024): https://ysph.yale.edu/hrl/news-article/yale-researchers-confirm-nine-arson-attacks-west-of-el-fasher-sudan/
- CIR, South Kordofan report (27 Apr 2026): https://www.info-res.org/sudan-witness/reports/conflict-displacement-and-infrastructure-damage-across-south-kordofan/
- Radio Dabanga on CIR findings (18 Jun 2024): https://www.dabangasudan.org/en/all-news/article/investigation-satellite-imagery-shows-over-50-villages-repeatedly-scorched-in-darfur
- Khthon: https://khthon.org/
- UNOSAT heritage report: https://www.unosat.org/static/unosat_filesystem/4225/CE20231504SDN_UNOSAT_Sudan_CHS_20251210_v1-1.pdf
- GMU fire detection paper: https://arxiv.org/html/2512.07925

## 2. Is radar already used for Sudan?

Only for Khartoum, and only thinly.

- **Conflict Ecology (Jamon Van Den Hoek, Oregon State)** runs Sentinel-1 radar damage
  mapping for Gaza weekly. Its Sudan work was "really localized on Khartoum" because
  pre-war imagery was missing (confirmed, MERIP interview, Feb 2026):
  https://www.merip.org/2026/02/mapping-destruction-a-conversation-with-jamon-van-den-hoek-of-conflict-ecology/
- **Purdue poster (Jiashu Hu, fall 2026)** compares radar, optical and night lights over
  Khartoum and reports radar was limited by "a gap of more than two years in image
  coverage" (confirmed, abstract only):
  https://docs.lib.purdue.edu/purduepolygradsymposium/2026fall/presentations/1
- **Sentinel-1 coverage gap.** After Sentinel-1B failed in Dec 2021, coverage outside
  Europe was best effort until Sentinel-1C restored the pair in 2025 (confirmed, ESA
  forum). That gap is likely why nobody built a Sudan radar series:
  https://forum.dataspace.copernicus.eu/t/missing-sentinel-1-iw-monthly-mosaic-coverage-2022-2025/4688

Open radar damage tools exist but were built and validated on cities:

- **PWTT, pixel-wise t-test on Sentinel-1 amplitude** (Ballinger): validated on Gaza,
  Ukraine, Syria, Iraq cities; the paper says it still needs testing in Africa and notes
  most buildings are smaller than two Sentinel-1 pixels: https://arxiv.org/html/2405.06323v1
- **Ukraine open-source damage tool** (Dietrich et al., ETH): Sentinel-1 time series plus
  ML, Ukraine only: https://arxiv.org/abs/2406.02506
- **Rohingya radar study** (Los Alamos): one village and one camp, no accuracy assessment;
  backscatter caught clearing after burning, not the burning itself:
  https://arxiv.org/pdf/2003.08874

No published study was found that tests radar on burned mud and thatch villages (tukuls)
in Darfur, Kordofan, Gezira or Blue Nile. **No one was found using L-band (NISAR or
ALOS-2) on Sudan conflict damage.**

NISAR status: L-band data are public through ASF since 20 July 2026 (acquisitions from 17
June 2026), and validated L2 products were released 6 Nov 2026 (confirmed). Whether NISAR
acquires every 12 days over Sudan is the mission design but was **unverified** here; check
with an `asf_search` query before relying on it.
- https://asf.alaska.edu/notices/nisar-l-band-data-now-publicly-available/
- https://science.nasa.gov/mission/nisar/

## 3. The gap, against the quality bar

The sharper variant: **"Can free radar see a burned village in rural Sudan?"** A
validation study that takes burning events the monitors above have already confirmed and
published, and measures whether Sentinel-1 (C-band) and NISAR (L-band) change detection
picks them up, with special attention to the June to September rainy season.

| Bar | Assessment |
|---|---|
| Novel | Yes. No rural Sudan radar validation found; PWTT authors say Africa is untested. |
| Actionable | Yes, if it works: Yale HRL and CIR both name cloud and revisit limits. A rainy-season radar check would fill a stated blind spot. If it fails, a clear negative result still saves them effort. |
| Reproducible | Yes. Sentinel-1 and NISAR are free; ground truth is from published reports. |
| Honest | Must report detection rates and false positives, and must say "change detected", never "atrocity confirmed". |
| Safe | Manageable with the guardrails below. |

Main risks to the idea itself:
- Rural tukuls are small relative to a 10 m to 20 m pixel. Detection may only work at
  the scale of a whole village footprint. (likely)
- Seasonal agricultural and wild fires look similar from space, as CIR itself notes for
  Kordofan. Radar alone cannot attribute a cause.
- NISAR only covers events from mid-2026 onward, so the 2024 Darfur razings can only be
  tested with Sentinel-1, where the coverage gap may bite.

## 4. Safety concerns specific to publishing this

1. **New detections are the dangerous part.** A radar flag on a village nobody has
   reported could point to survivors, hiding places or displacement routes. Never publish
   new locations; report only at state or locality level, and share any new detection
   privately with an established monitor (Yale HRL or CIR) first.
2. **Ground truth stays at their resolution.** Use only events those groups already made
   public, and do not republish their coordinates in this repo.
3. **Misattribution.** Radar sees change, not who caused it. A false "burning" claim in
   Sudan's information war can do real harm (the viral El Fasher "bodies" image that was
   2022 cattle is the cautionary case).
4. **Perpetrator learning.** Publishing exactly what radar can and cannot see could help
   someone hide destruction. Publish methods at the level of the academic papers above,
   and keep per-village results out of public outputs.
5. **Separation from defense work.** Keep this repo free of defense-side references so the
   humanitarian work stands on its own.

## Where I looked, and what I couldn't open

Looked: Yale HRL reports and news pages, CIR Sudan Witness reports, Khthon's site, UNOSAT,
Radio Dabanga, Amnesty news, MERIP, arXiv (PWTT, Ukraine tool, Rohingya, GMU fire paper,
Gaza InSAR), Copernicus and ASF notices, NASA NISAR pages, ESA forums.

Could not open: CIR's fire map methodology page (loaded as metadata only), NASA Earthdata's
NISAR product release page (site error), the full Purdue poster PDF. Bellingcat's Sudan
coverage was seen only through search results.
