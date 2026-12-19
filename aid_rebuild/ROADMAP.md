# aid_rebuild roadmap

Goal: a sourced, checkable base for re-establishing US aid where it was removed, organised
so it answers "what would restarting aid in this place take, and what does the record say
works?" Asia-Pacific allies and partners first. Public data only.

## Done
- **Round 1 (19 Dec 2026, PR 151):** 175 claims on cuts, lessons and doctrine; the channel
  ontology inside hontology; 7 claims rechecked at source.
- **Round 2 (19 Dec 2026):**
  - Rechecked all 109 remaining claims that a channel, change or lesson rests on: 98 passed,
    11 had one detail wrong and were rewritten to what the page says (originals kept in
    `data/rechecks.json`), none failed.
  - 42 claims comparing what China actually disbursed with what it pledged, and with US
    aid, across the Asia-Pacific (`research/china.md`).
  - A US aid ledger from ForeignAssistance.gov's own data, FY2019 to FY2026, all countries,
    and 121 measured channels for 25 Asia-Pacific countries (`fa_ledger/`,
    `research/ledger.md`).

- **Round 3 (19 Dec 2026):**
  - Rechecked all 42 China claims: 34 passed, 8 corrected, none failed.
  - Streamed ForeignAssistance.gov's 3.7 GB activity file into a partner-type table and a
    US-to-DAC crosswalk. Found and fixed a round-2 error: MCC obligates whole compacts in
    one year, which had made Indonesia's and Nepal's compacts look like cuts. MCC is now
    measured on disbursements (`research/ledger.md`, "Correction to round 2").
  - 43 claims and 8 cut-and-restore cases from CRS, State, the Federal Register and the
    congressional record (`research/cases.md`); three new lessons.

- **Round 4 (19 Dec 2026, scheduled run):**
  - Rechecked all 43 case claims: 38 passed, 5 corrected (for example, CRS's Burma FY2012
    humanitarian line sits inside the $38.1M, not on top of it), none failed.
  - Counted the activities still receiving money each year (`fa_ledger/activities.csv`):
    USAID activities with any disbursement in the six largest cuts fell from 1,015
    (FY2024) to 85 (FY2026 to about August), while State's, MCC's and the Peace Corps'
    held up (`research/ledger.md`).

## Next, in order
1. **Map the FY2026 accounts** (NSIP, IHA) onto the crosswalk once ForeignAssistance.gov
   reports FY2026 by account.
2. **A "live channels" list per country:** the State, MCC and Peace Corps activities still
   disbursing in FY2026, by sector and partner type, as the starting points for a restart.
3. **Rerun the ledger when ForeignAssistance.gov posts FY2026 updates**
   (`python aid_rebuild/fa_ledger/build.py FILE --new-release`), and record which channels
   restarted.
4. **A per-country "restart brief" export** from `query rebuild`, for allies' and partners'
   policy staff: the first channel the record suggests, what it needs, and what is unknown.

## Not planned
- Anything about Israel or Gaza.
- Locating people or facilities; the graph refuses coordinates.
- Publishing any of this without the owner's yes on the full text.
