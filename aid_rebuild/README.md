# aid_rebuild: where US aid was cut, and what it takes to restart it

A sourced research base and a working ontology for re-establishing US humanitarian and
development aid in places where it was removed, with weight on US allies, the
Asia-Pacific and competition with China. Public, unclassified sources only.

Built 19 December 2026 from 217 claims, each tied to the page it was read in (144
sources): official records (GAO, CRS, inspectors general, statute, appropriations),
public joint and DoD doctrine, budget documents, aid-tracking datasets, think-tank
analysis from across the spectrum, and news. 149 claims were read in the primary page;
68 rest on reputable secondary sources. A second reader reopened the source of every
claim the ontology rests on (116): 104 matched, 11 had one detail wrong and were rewritten
to what the page says, and 1 was only partly re-read. Alongside the claims is a ledger of
US obligations and disbursements from ForeignAssistance.gov's own data (`fa_ledger/`).

## What the research found

1. **Money is not the limit; delivery is.** Congress kept foreign aid near prior levels
   for FY2026 (about $35.0B, down 3.6%) under new account names, but USAID staff went
   from about 13,600 to 241 and about 6,780 of 7,510 awards were terminated (GAO,
   September 2026). A rebuild is limited by people, partners and award mechanisms.
2. **Every return in the record started with one narrow channel.** Burma 2012
   (health through NGOs from Bangkok, then a small mission), Vietnam 1991 to 2000
   (prosthetics, then an office nine years later), Ecuador 2014 to 2020 (migrant
   response, then an MOU, then a presence). Each was tied to a diplomatic step.
3. **USAID's Asia-Pacific programs were cancelled almost entirely, except where ally
   interests bought waivers.** CGD estimates 95-100% of the country programs in the Philippines,
   Indonesia, Cambodia, Nepal, Sri Lanka and Papua New Guinea were cut. Demining in
   Cambodia, war-legacy work in Vietnam and Rohingya food survived through waivers or
   quick restarts. Those are the cheapest footholds for a wider return.
4. **China did not fill the gap.** Every quantitative source found (Lowy's 2026 Southeast
   Asia and Pacific maps, AidData, CGD) says so. China pledged fast after disasters ($137M
   for the Myanmar earthquake, against a $13.9M first batch) and gave a few small grants
   (Cambodian demining, Rohingya cooking gas). Where it is large, its money is mostly
   non-concessional loans, and much of it was never spent: in the Philippines, under $1B
   of about $29B committed in 2015-22. The US had been the region's largest grant donor.
5. **ForeignAssistance.gov's own data:** new US obligations to 25 Asia-Pacific countries
   fell 49% in FY2025 (62% without the Compact states). Health held up best (-15%);
   governance (-81%), education (-78%) and economic development (-73%) fell furthest. Only
   $115M was obligated in FY2026 to about August, a floor because reporting lags.
6. **Military doctrine assumes a civilian aid agency exists.** JP 3-29 names USAID as
   lead for foreign disaster relief, and DoD Directive 3000.05 makes it the lead
   implementer for stabilization. DoD's own humanitarian money (OHDACA) fell from
   $225.8M in FY2024 to a $78.2M request for FY2027, and its laws need a civilian partner
   to assess and distribute. After the 2025 Myanmar earthquake no US disaster team
   deployed.
7. **What is hardest to rebuild:** experienced people (every civilian surge corps since
   2004 went underfunded), local partners (closed first), unbroken data series (famine
   early warning and health surveys went dark in 2025; the gap months are lost), and
   commodities in the pipeline.

Each point is a Lesson in the graph with its tier, the claims behind it and the claims
that contest it. Where sources disagree (for example five different counts of terminated
awards, by date and definition), the disagreement is recorded, not averaged.

## The ontology

The unit is the **channel**: one way US aid reached one place (place x sector x
mechanism x partner), with a status and a dated history of changes, including other
donors' pledges in the gap. Places, sectors and capabilities are facets. The comparison
of shapes and the case tests that chose it are in [`DESIGN.md`](DESIGN.md).

It lives in the existing `hontology` package (no second graph). Today: 152 channels (31
built by hand from claims, 121 measured from ForeignAssistance.gov), 47 dated changes, 7
cut-and-return cases, 10 capabilities and 16 lessons. The sector facet is
ForeignAssistance.gov's US categories.

```
pip install -e ./common -e "./ontology[test]"
python -m hontology query rebuild PHL          # one place: channels, history, gap fillers, analogues, lessons
python -m hontology query rebuild REGION/southeast-asia
python -m hontology query lessons              # every lesson with its computed tier
python -m hontology query channels terminated  # every channel with one status
```

| Path | What it is |
|---|---|
| `data/claims.jsonl` | 175 sourced claims: text, label, place, period, source and its address, any disagreement |
| `data/channels.json`, `data/changes.json` | Aid channels and their dated changes, each tied to claims |
| `data/cases.json` | Seven cut-and-return cases used as analogues |
| `data/capabilities.json`, `data/lessons.json` | What is hard to rebuild, and lessons tied to it |
| `data/rechecks.json` | Claims a second reader reopened at the source, with the result and any original text |
| `fa_ledger/` | `build.py` turns ForeignAssistance.gov's USG sector file into `ledger.csv` (all countries, FY2019-FY2026) and `measured_channels.csv`; `summarize.py` writes `summary.md`; `provenance.json` holds the file's address and SHA-256 |
| `research/china.md` | What China actually disbursed versus pledged, against US aid, by country |
| `research/ledger.md` | What the ledger shows, and where it disagrees with CGD and Lowy estimates |
| `ROADMAP.md` | What is done and what comes next |
| `research/cuts.md` | Where and when aid was cut, by country and sector; who filled gaps; data standards |
| `research/lessons.md` | Inspector-general, GAO and institutional-history lessons, and the debate on where aid should sit |
| `research/doctrine.md` | Joint and Army doctrine, DoD's own aid authorities, Indo-Pacific practice, CORDS and the Marshall Plan |
| `VALIDATION.md` | What was rechecked and what could not be verified |

## Limits

- Country figures for 2025 cuts are estimates by CGD and the Lowy Institute from award
  lists; they measure different things (obligations, disbursements, program counts) and
  are not compared directly.
- Some doctrine (current JP 3-07, JP 3-57, JP 3-08) could not be opened; older editions
  were read and are labelled as such.
- Nothing here is classified, restricted or leaked, and no private individual is named.
  One item touches contingency planning: public commentary on Taiwan and Ryukyu disaster
  scenarios is mentioned in `research/doctrine.md` as public analysis only. Nothing was
  found that needs prepublication review, but that line should be kept framed as
  commentary if anything is published from it.
- ForeignAssistance.gov itself was not reachable from the build machine; the file came
  from the host its download page uses, and its totals match Pew's published figures
  from ForeignAssistance.gov to within 1% (`fa_ledger/provenance.json`).
- Next steps are in [`ROADMAP.md`](ROADMAP.md).
