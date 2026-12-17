# Validation log: climate_extremism

Each pass reruns a sample of the numbers from the original publishers, re-reads the
cited sources, checks that no made-up data sits outside test fixtures, and records what
was fixed or retracted. Earlier passes are summarised in [../RETRO.md](../RETRO.md).

## 17 December 2026 (evening), after Amendment 3

Command, with sample years not used in the first pass:

    python scripts/validate.py --years 2014 2022 --chirps-year 2016 \
        --gauge-areas mali_north_centre euphrates_tigris

### Numbers rerun from the real sources: 21 of 21 checks pass

| Check | Result |
|---|---|
| PERSIANN-CDR and CMORPH-CDR, 2014 and 2022, downloaded again from NOAA's open buckets | 365 files each year, valid days identical, largest monthly-sum difference 0 mm |
| CHIRPS v3 2016, downloaded again from UCSB | missing cells identical, largest difference 0 mm |
| Georeferencing, one day each of PERSIANN, CMORPH (19 Jul 2016) and CHIRPS (Jul 2016), looked up by each file's own latitude and longitude | largest difference 0, 8.6e-07 and 1.3e-05 mm |
| UCDP GED 26.1 downloaded again | 39,122,522 bytes, SHA-256 identical, 417,968 rows |
| Events per treated area recounted with plain csv and shapely, not the project's reader | 1,869 / 597 / 302 / 3,028 / 8,251, all equal to the committed counts |
| GHCN-Daily gauge files refetched | central and northern Mali 2,854 station-days, Euphrates and Tigris 1,082, both equal |
| Every results table recomputed from the caches | area_years.csv, tests.json, events/area_seasons.csv and events/tests.json byte-identical, Amendment 3 included |

### Citations: 14 sources re-read, 4 fixed, 1 note added

Each source was opened on the publisher's, DOI, PubMed, repository or official data
page; a search snippet did not count.

- **OK as cited (10):** Mach et al. 2019; Burke, Ferguson, Hsiang and Miguel 2024;
  Kelley et al. 2015; Pham-Duc et al. 2020; adelphi 2019; Weidmann 2016; Harari and La
  Ferrara 2018; Wikipedia's 2009 Boko Haram uprising page; the CFR al-Shabaab
  backgrounder; the CHIRPS v3 page. PERSIANN-CDR's GPCP adjustment and CMORPH-CDR's CPC
  gauge correction are now marked confirmed; that GPCP's gauge part is GPCC stays likely.
  UCDP's CC BY 4.0 licence is confirmed on its download page.
- **Fixed, overstated:** Adams et al. 2018 was said to find studies cluster in
  "English-speaking" places. The abstract says only "a few accessible regions", and the
  full text could not be read, so the words were dropped.
- **Fixed, misused:** Eck 2012 was cited as showing under-recording where reporters and
  phones are scarce. It compares UCDP GED with ACLED and their reliance on media; it is
  now cited for that.
- **Fixed, wording:** Selby et al. 2017 tests drought as a cause of the Syrian civil
  war's onset; the line now says so.
- **Note added, onset source:** the CTC Sentinel profile (Nsaibia and Weiss, 2018) dates
  Ansaroul Islam's first attack to 16 December 2016 and calls it the start of the
  northern Burkina Faso insurgency; the 2015 events it lists are the Tambao mine
  kidnapping (April) and an attack in the west by a predecessor group (October). So the
  pre-registered 2015 Liptako onset is weakly supported. The test was not changed. An
  unplanned recheck with onset 2016 gave the same part 1 results (H1 mean -0.0007,
  95% -0.074 to +0.077, vs +0.0003 committed; H2 and H3 unchanged; none pass) and an
  identical Question 4; Question 5 does not use onset years.
- **Relabelled, no source:** "effects show up mostly where livelihoods depend on
  rain-fed farming and the state is weak" moved from likely to unverified. Raqqa
  (Jan 2014), Mosul (Jun 2014), the 2005 to 2011 AQIM attacks in southern Mauritania,
  and "national services and GPCC hold more gauges than GHCN-Daily" have no source in
  the files; marked unverified where they appear in the pre-registration note.

### Made-up data: none outside tests

`tools/check_real_data.py` reports 0 problems. The only random number generators in
`climate_extremism/src`, `scripts` and `common/src` resample real data (bootstrap and
permutation, fixed seeds). The two new shared-code tests carry the made-up-data marker.

### Findings changed by this pass and the retest before it

- **Retired:** the Euphrates and Tigris dry-season link (Amendment 3). The study now
  reports no rain-fighting link that survives in any of the five areas.
- **Stands:** the first part's null (the two satellite records did not drift apart
  after onset), Question 4's null, Question 5 as written (the rainfall record chosen
  changes what a simple study finds), and the near-stop of open GHCN-Daily gauges in
  central Mali and along the Euphrates (counts refetched above).
