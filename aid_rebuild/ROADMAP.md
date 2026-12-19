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

## Next, in order
1. **Recheck the China claims (d-001 to d-042) at the live pages.** Many were read from
   stored copies; the one lesson resting mostly on them is still at the lower tier.
2. **Dated crosswalk from US categories to DAC purpose codes and the FY2026 accounts**
   (NSIP, IHA), so channels can be matched to OECD and Lowy figures.
3. **Award-level channels for the six largest Asia-Pacific cuts** (Indonesia, Philippines,
   Nepal, Bangladesh, Myanmar, Sri Lanka): which mechanisms and partner types ended, from
   ForeignAssistance.gov's complete file (3.7 GB; stream it, commit only the extract).
4. **More return cases checked at source:** Cambodia after 1997, Myanmar after 2021,
   Indonesia's post-1998 transition, Nepal's MCC pause and resumption.
5. **Rerun the ledger when ForeignAssistance.gov posts FY2026 updates**
   (`python aid_rebuild/fa_ledger/build.py FILE --new-release`), and record which channels
   restarted.
6. **A per-country "restart brief" export** from `query rebuild`, for allies' and partners'
   policy staff: the first channel the record suggests, what it needs, and what is unknown.

## Not planned
- Anything about Israel or Gaza.
- Locating people or facilities; the graph refuses coordinates.
- Publishing any of this without the owner's yes on the full text.
