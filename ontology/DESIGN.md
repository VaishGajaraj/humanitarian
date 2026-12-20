# Ontology design: typed objects, links and actions for this repository

18 December 2026. Status: a working first slice (`ontology/src/hontology`), tested on the
repository's own findings, sources and Sudan event tables. Labels as elsewhere:
**confirmed** (read in a primary source today), **likely**, **unverified**.

## Short version

This folder is a bookkeeping layer. It lists each finding the repository has made, the
data and sources behind it, and the checks done on it. A finding may go into a public post
only after two checks pass: its numbers are recomputed from the saved data, and its cited
sources are read again. As of 19 December 2026, 13 of 14 findings pass; only the Sudan fire
finding does not, because its data (village outlines) is kept out of the repository. The rest of this
document explains the design in more detail.

## 1. The idea in one paragraph

A typed graph tells an agent what exists (findings, sources, datasets, checks) and how
it connects. An action layer tells it what it may change, and only through named,
checked steps. They need each other. A typed graph that agents write to freely fills
up with half-checked links. A set of checked actions over untyped files has nothing to
check its preconditions against, such as "has this finding been checked since its text
last changed?". Palantir's documentation puts it as "semantics must be paired with
kinetics" [confirmed, 1]. Branches answer a different question: when may an agent's
change become the shared state? In this design an agent's actions are staged on a
branch, as the concrete edits they made plus a fingerprint of everything they read.
Merging reruns each action against today's main state, and refuses if anything the
agent read has changed since or the edits come out different. The action layer keeps
each write legal. The branch keeps a legal write from landing on a world that has
moved on.

## 2. What was built, and where I pushed back

| Asked for | Built | Why |
|---|---|---|
| Omnigraph `.pg` schema and engine | One Python schema (`schema.py`) that checks every write, exported to Omnigraph's `.pg` syntax (`schema.pg`). The engine is **not** installed. | Omnigraph ships as a Rust binary from an install script or Homebrew, with a TypeScript SDK and no Python one [confirmed, 5]. Installing a binary from a script needs your yes, and this repository's tools are all Python. The `.pg` export lets you try the same design in Omnigraph later without keeping two copies by hand. It was written from the docs' grammar and has **not** been parsed by the engine [unverified]. |
| Foundry-style action layer | Eight typed actions with preconditions, returning edits that are checked before anything is written (`actions.py`). | Kept. This is the part that pays off for a one-person research repo: it is how "a claim cannot go into a post without a current rerun, a reread of its source, and a source" becomes code instead of a habit. |
| Policy as code (Cedar) | A dozen lines of Cedar-style rules (`policy.py`): nothing is allowed unless a permit rule matches, and a forbid rule always wins. | Cedar itself would be a new dependency for four rules. The rules are in one readable place, so moving them to Cedar later is mechanical. |
| Branch per agent, human-reviewed merge | `branches/<name>.jsonl` staged on a git branch, reviewed in the pull request, merged by `python -m hontology merge`, logged in `log/main.jsonl`. | Git already does the versioning and the review. The ontology adds the part git can't do: refusing a merge whose inputs changed (section 7). |
| Hybrid retrieval (graph + BM25 + vectors) | Typed traversals, plus a small BM25 search that only picks where to start and then hands back typed neighbours. No vectors. | The graph has 243 objects. Embeddings would add a model download and buy nothing at this size. |
| Dynamic layer: simulations feed the graph | Not built. Main is rebuilt from the committed files on every run, so a reworded finding shows up at once, and any check made before the change reads as stale. | Simulated outcomes don't belong in this repository: every result comes from real data. The "feedback loop" that matters here is that a changed finding drops back to "unchecked" automatically. |

Main is never stored. It is rebuilt each time from the files already in the repository
plus the merged log, so another thread's pull request that rewords a finding needs no
sync step. Nothing can edit main except a merged action.

## 3. Sources read

1. Palantir, *The Ontology system* (architecture centre): objects, properties and links
   as the semantic layer; "semantics must be paired with kinetics"; data, logic, action
   and security integrated, with access control over both people and AI agents.
   palantir.com/docs/foundry/architecture-center/ontology-system/ [confirmed]
2. Palantir, *Core concepts*: "An object type is the schema definition of a real-world
   entity or event"; "A link type is the schema definition of a relationship between two
   object types"; actions, functions and interfaces defined the same way.
   palantir.com/docs/foundry/ontology/core-concepts/ [confirmed]
3. Palantir, *Action types overview*: an action is "the definition of a set of changes or
   edits to objects, property values, and links that a user can take at once", with side
   effects such as notifications, and edits written to a writeback dataset.
   palantir.com/docs/foundry/action-types/overview/ [confirmed]. The detail on submission
   criteria sits on pages not read here [unverified].
4. Wilczynski, Gregoire-Wright and Jackson, *Concept-centric Software Development*,
   arXiv:2304.14975 (2023). The first author is from Palantir. Software is organised
   around shared, governed "concepts". [confirmed that it exists and who wrote it; only
   the abstract was read]
5. ModernRelay, Omnigraph README and docs (github.com/ModernRelay/omnigraph, version 0.14,
   MIT licence). Branchable graph on the Lance format; `.pg` schemas with `@key`,
   `@unique`, `@index`, `@range`, `@check` and `@card`, enforced on every write; stored
   `.gq` queries; three-way merges that refuse on seven kinds of conflict; Cedar policy
   enforced server-side on every mutation; graph, BM25 and vector search fused in one
   query; MCP endpoint. [confirmed from the README and docs site. The docs give no full
   grammar, so `schema.pg` here is a best reading of it.]
6. *The Ontological Intelligence Stack*: **not found**. A search turned up a Substack post
   called "What a Modern Ontology Stack Actually Looks Like" and an INCOSE 2024 paper,
   *Towards a Systems Engineering Ontology Stack* (Gregory and Salado). Neither has that
   title, so it isn't relied on here.

## 4. What the audit found: where meaning is ambiguous today

All found by building the graph from the committed files. Nothing has been changed in
those files; each is an open question in section 9.

- **Findings live in site view files, not in one table.** There are 10 findings in
  `site/views/*.json`, each with a label, scope, caveats and the write-up it is stated
  in. Ten is fine, but the many bold findings in READMEs and ledgers are not objects at
  all.
- **Checks are prose.** Five `VALIDATION.md` logs exist. No finding is linked to a check
  of it **by name**: each log covers a folder. Before today, the graph shows 0 of 10
  findings as checked by name. I recomputed five findings' headline figures from their
  committed datasets with the site's own code (branch `verify-stats-2026-12-18`, now
  merged). Four had at least one figure stated in their text, and every stated figure
  matched. `radar-world` states none of its three figures as numbers ("nearly a
  quarter" for 25.5%), so it reads "not stated", not "pass".
- **Sources are free text, spelled several ways.** The same catalogue appears as
  "Microsoft Planetary Computer, Sentinel-1 GRD catalogue", "Sentinel-1 on Microsoft
  Planetary Computer" and "Microsoft Planetary Computer (Sentinel-1)". `ingest.py` now
  maps each spelling to one source id by hand, and stops on any spelling it has not seen.
- **The fire finding's sources are too wide.** `sudan-fire` lists the whole
  `sudan_radar/data/sources.csv` as its dataset, so the graph credits the CIR South
  Kordofan report too, which the finding doesn't use. Its counts come from per-village
  results kept out of git on purpose, so the graph can't link it to the event tables it
  was computed from.
- **The event tables still say "burned".** All 41 North Darfur rows in
  `events_yale_hrl_2024.csv` have kind `burned`. The Dec 17 correction says Yale's report
  calls them razed. Settled on 18 Dec: "burned" is the field's usual word and stays (section 9).
- **One column carries a relation.** Control rows put "same sites as yhrl24-01" in
  `source_org`. The graph turns that into a `CONTROL_FOR` link. A column of its own would
  be cleaner.
- **"Likely" means two things.** It is used both for "consistent sources" and for "a
  novelty claim that rests on a search" (`site/site.json`).

## 5. Nouns: object types

Each kind of thing in the record has a fixed list of fields, each of a fixed type. A
write with an unknown field is refused, and so is any map position or shape. Each object
is named by the id the repository already uses.

| Type | Named by | Fields it must have | Notes |
|---|---|---|---|
| Source | `id` | kind (investigation, data_catalogue, official, reference), name, label | Publisher, date and web address are optional, but a source marked confirmed must give the address it was read at. |
| Dataset | `path` | columns | One file in the repository. Row count is kept for CSVs. |
| Area | `id` (country code, or country code/region) | level (country, admin1), name | Never a point or a shape. |
| Event | `id` | kind (burned, razed, control), window_start, window_end, label, data_file | Ids and dates only. Positions stay outside git. |
| Finding | `id` (the site page's id) | tool, title, text, label, doc, digest | `digest` is a fingerprint of the text, label and scope. A check records the digest it saw, so a reworded finding needs a new check. |
| Correction | `id` | date, kind (corrected, retired), text, doc | |
| Validation (a check) | `id` | date, method, result (pass, fail, not_stated, area_checked, not_possible), scope (finding, area), note | `not_possible` means this kind of check cannot be done for the finding; the note says why. |
| Preregistration | `path` | title | A test written down before its data was looked at. |
| PostDraft | `path` | title, status (draft, approved_by_owner) | There is no "published" status, because publishing happens outside this tool. |

## 6. Relationships: link types

The count limits apply to each starting object, and are checked after each whole action.

| Link | From → To | How many per starting object |
|---|---|---|
| DRAWS_ON | Finding → Dataset | at least 1 |
| FROM_SOURCE | Dataset → Source | any |
| STATED_IN | Finding → Source | any |
| CORRECTS | Correction → Finding | exactly 1 |
| VALIDATES | Validation → Finding | exactly 1 |
| REPORTED_BY | Event → Source | exactly 1 |
| IN_AREA | Event → Area | exactly 1 |
| LISTED_IN | Event → Dataset | exactly 1 |
| CONTROL_FOR | Event → Event | at most 1 |
| TESTS | Finding → Preregistration | any |
| STATES | PostDraft → Finding | any |

On 20 Dec the record built from the repository's files held 1,055 objects and 2,183
links.

## 7. Verbs: actions, their rules and who may run them

An action checks that everything it names exists and that its own rules hold. It then
**returns** its changes. Nothing is written until those changes pass the type and count
checks on a copy of the record.

| Action | Must hold first | What it adds |
|---|---|---|
| `register_source` | A new lower-case id. A confirmed source needs its address. | Source |
| `record_validation` | The finding exists, and any document it cites is a file in the repository. | A check of the finding (with its current digest) + VALIDATES |
| `verify_stats` | The finding's page has figures. Each is worked out again from the saved data with the site's own code (`site/build.py`). A figure the finding states must appear in its text. | as above, method `recomputed_from_dataset` |
| `record_correction` | The cited document exists. | Correction + CORRECTS |
| `link_preregistration` | Both exist. | TESTS |
| `attach_claim_to_post` | The post is a draft. The finding is not unverified, is checked (section 9) on its current wording, has **no correction since**, and has **at least one source** behind its data. | STATES |
| `approve_post` | Every claim in the post still meets the rule above. | PostDraft status `approved_by_owner` |

Who may do what (`policy.py`). Nothing is allowed unless a rule allows it, and a rule
that forbids always wins:

- agents and the owner may run actions on a branch;
- nothing writes to main except a merge;
- only the owner may run `approve_post`; agents and reviewers are refused it;
- reviewers and the owner may merge.

The command line takes the role as a flag, so this guards against an agent's mistakes,
not against an attacker. Real identity is GitHub's: who merged the pull request.

**How a change gets merged.** `stage` saves each action with its inputs, role, changes
and a fingerprint of every object it read. `diff` shows what would change on main.
`merge` (reviewer or owner) refuses if any object read has changed on main since. It
runs each action again on today's main and refuses if the changes come out different,
then adds them to `log/main.jsonl`. A merge is all or nothing. CI (`check`) fails if the
log no longer replays onto today's files, or a staged branch no longer applies. So an
agent works like this: make a git branch, stage actions, open a pull request that shows
`branches/*.jsonl`, get it reviewed, merge with the command, commit the log, merge the
pull request.

Tried on real data on 18 Dec: an agent was refused `approve_post`; `attach_claim_to_post`
was refused for `sudan-fire` (no check of it); a note holding a map position was
refused; and a merge was refused when a finding changed under a staged branch (in
tests).

## 8. Questions an agent should ask the record

Each answer lists ids, so an agent can cite exactly what it read.

1. `query claim <finding>`: the finding, its caveats, data, sources, checks (current or
   out of date), corrections, pre-registrations and the posts that state it, and whether
   a post may state it now, and if not, why. **Run this before restating any finding
   anywhere.**
2. `query ready`: every finding, its tier and what stands between it and a post. On
   20 Dec, 13 of the 14 findings on main pass in full. Only `sudan-fire` does not: its
   figures come from village outlines kept out of git.
3. `query source <source>`: if this source turned out wrong, which data, findings and
   posts would need checking again. On 20 Dec, Sentinel-1 on Planetary Computer fed 14
   datasets and 9 findings.
4. `query area <area>`: events in a country and its regions, by kind, by the group that
   reported them and by file, and any reported event without a comparison window. For
   Sudan: 55 burned villages and 110 comparison windows, from 2 Yale reports. Every
   burned village has a comparison.
5. `query search <words>`: a keyword search over findings, sources, corrections and
   posts. It only picks where to start; each hit names the query to run next.

## 9. Questions answered, and those still open

Answered on 18 Dec 2026:

1. **What counts as checked.** A finding needs both a passing rerun of its figures
   (`recomputed_from_dataset` or `rerun_from_source`) and a passing reread of its cited
   source (`citation_reread`), both made on its present text and not followed by a
   correction. That is tier `full`. One kind alone counts only where the other is recorded
   with the result `not_possible` and a reason; that is tier `single`, and `query claim`
   and `query ready` show the tier so a post can say which it is. On 18 Dec the sources
   behind four findings were reread: conflict-dark, nisar and radar-crisis pass in full.
   people-dark failed its reread: Natural Earth's own listing says its city populations are
   old, of mixed dates and meant to size labels, and the finding counts people from them
   without saying so. It needs that caveat, or a dated population source, before a post.
   The validation notes in `log/main.jsonl` name each page read.

   Fixed on 19 Dec 2026 after a code review: the most recent check of each kind decides, so a
   later failure takes `full` away and a later pass restores it (before, any earlier pass
   counted for ever). Figures must match as whole numbers, so "40" no longer matches inside
   "140" and "1%" not inside "91%". Rerun that day, people-dark's two figures (167 million,
   40 countries) are not in its text; the 18 Dec pass had matched "40" inside "140". Its tier
   was already none, so nothing published changed. A merge now checks each staged line's role
   against the policy again.

   Added on 19 Dec 2026: a view may list `checks`, the figures its finding states, written
   like `stats` (a `where` can now take a list or a rule, `agg` can be `mean`, and a `ratio`
   gives a sum over sum per group, such as an area-weighted share per quarter). `verify_stats`
   recomputes stats and checks together, and every check must be found in the finding's
   text or caveats, or the rerun fails: a figure the finding states that its own data no
   longer gives is a disagreement, not a miss. With checks added, climate, flight-jamming,
   geolocate, radar-blind and radar-world reproduce every figure they state, and their
   cited sources were reread the same day, so all five pass in full. Two findings now state
   the exact figures behind a rounded phrase: radar-world gives 21% to 25% beside "nearly a
   quarter" and 0.7% to 2.9% in place of the rounded "1 to 3%", and
   geolocate gives the current tool's 8% to 22% and 28% to 71% beside the first version's
   figures, as its results README already did.

   people-dark, 19 Dec 2026: recounted from the EU Joint Research Centre's GHSL population grid
   (GHS-POP R2023A, 2020 and 2025 epochs, straight-line years between), so it now counts
   everyone in every country rather than Natural Earth's listed cities. From 2022 to 2024,
   4.5% to 4.9% of the world's people, 350 to 380 million a quarter, lived where free radar
   went dark; 1.5% in 2025. Its new text was rerun and its new source reread the same day,
   so it passes in full; the 18 Dec failure was on the old text and no longer counts.

   Reviewed the same afternoon by a second pass that had not written the work. Fixed: a
   figure match now refuses a sign it was not computed with ("0.000" no longer passes inside
   "+0.000"); people-dark's checks now cover its numbers of people (352 and 383 million), not
   only its shares; its 2025 figure is split by quarter, because the yearly 1.5% averaged a
   first quarter at 3.9% with three nearly covered ones; and flight-jamming quotes the median
   crisis country-quarter (2%) and the count below half (282 of 323), because its pooled 7% to
   15% range mixed a different set of countries each quarter (15 to 35). Claims a check
   cannot test (such as "China had the largest number in every year") still rest on the
   README and the review, and the validation note says which figures were checked.

   Later on 19 Dec the three findings other work had added (aid-asia-pacific, first-image,
   sea-indo-pacific) got checks for every figure they state and a reread of their sources;
   all three pass in full, so 12 of 13 findings are ready and only sudan-fire is not. The
   checks found one wrong claim: sea-indo-pacific said Guam's waters were among those that
   lost the most when Sentinel-1B failed, but Guam's rise (73% to 90%) was smaller than the
   Korea Strait's, the Sea of Japan's and the East China Sea's. The page now says so, with a
   dated correction.
2. **Which word for the Yale villages.** Keep "burned". It is the word most people in this
   field use for villages seen destroyed by fire from space: Human Rights Watch ("at least
   43 villages were burned", World Report 2025, Sudan chapter), the Centre for Information
   Resilience's Sudan Witness ("partially or completely destroyed by fire", "burnt", 28 Mar
   2024), and Yale HRL's own text ("deliberately burned down at least 41 rural farming
   communities"). Yale's titles say "razed" and "systematic razing", and its El Fasher note
   says "razed by apparent arson". So `events_yale_hrl_2024.csv` already uses the common
   word and is unchanged. The rest of the repo was switched back to "burned" the same
   day, with Yale's titles still quoted as written (`research/2026-12-18-burned-not-razed.md`).

Still open:

3. **Should the site views name their sources per finding**, instead of a whole sources
   table? Done for `sudan-fire` on 19 Dec: a dataset may list the `rows` of a sources table
   the finding rests on (the two Yale reports), and only those count as its sources. Other
   views can do the same when they use a sources table.
4. **Split "likely" into two labels?** For example "likely" for consistent sources and
   "searched" for novelty claims.
5. **Try real Omnigraph?** It's worth it only if the graph grows past what plain files
   handle, or if the aid proposal below goes ahead. It needs your yes to install the
   binary.

## 10. Proposal: the same model for aid work, through a US and allied lens

Written 18 Dec 2026, following your rule that the work should matter to US strategy
abroad and to its allies, with Asia-Pacific and China welcome. Public data only.

**What got built since (19 to 20 Dec).** A different version of this idea now exists:
the aid rebuild layer (`src/hontology/aid.py`, explained in `aid_rebuild/DESIGN.md`).
Its basic unit is a "channel": one way US aid reached one place (the place, the sector
such as health, how it was delivered and through which partner), with its status and a dated history. Every
object traces to a sourced claim. It answers "what was cut here, and what would it take
to restart?", and `brief` writes a one-page restart note per country. The rest of this
section is the original plan for joining awards across public aid datasets, which is
still not built.

**Why the model fits.** US aid data is now scattered and changing. USAID stopped
administering awards on 1 July 2025, and State now manages the roughly $52.1 billion of
remaining active awards. GAO (GAO-26-108607, 30 September 2026) found State "lacks
complete and accurate data about foreign assistance awards, grants, and staffing"
[confirmed]. A record that joins the same award across public datasets, and
records where they disagree, is the same kind of cross-checking this repository
already does between two satellite archives.

**Added types.** Funder (government or multilateral), Award (one obligation, by its
public award id), Implementer (organisations only, never people), Activity, Sector,
Transaction (obligation or disbursement, by fiscal year), Plan (OCHA response plan),
Presence (an organisation working in an Area, from 3W tables), and Mismatch (two
sources disagree on the same award or figure). Links: Award FUNDED_BY Funder,
IMPLEMENTED_BY Implementer, IN_AREA Area, IN_SECTOR Sector, REPORTED_IN Source; Mismatch
BETWEEN Source and Source.

**Sources to ingest, in order.**

- ForeignAssistance.gov, the US government's public foreign assistance data. Its
  download page could not be read here, so the files and fields still need confirming
  [unverified].
- IATI, where US agencies and many allies publish activity-level data [likely].
- OCHA's Financial Tracking Service and HDX 3W tables, for who is funding and working
  where in each crisis [likely].
- For China, AidData's *Global Chinese Development Finance Dataset* 3.0: 20,985
  projects in 165 countries, $1.34 trillion, commitments 2000 to 2021, published
  6 November 2023 [confirmed]. Its page states no licence, so reuse terms need checking
  before anything is published.

**Questions it could answer.**

- Where did US-funded awards stop after January 2025, and in which crises did another
  donor's funding rise or not?
- Where does the same award differ between the US government's own data and IATI?
- In Pacific island and Southeast Asian states, where do US and allied projects sit
  beside Chinese-financed ones, by country and sector, and how did that change after
  2025?

Each would join the existing coverage ledgers by country and quarter: did the
satellites go dark where aid also stopped?

**Guardrails before any of it is public.**

- No private individuals.
- Implementers by organisation only. Naming small local partners in conflict areas can
  put staff at risk, so local partner names stay out of anything public even when a
  dataset carries them.
- Country and region level only.
- Nothing leaked, hacked or restricted.
- **Anything about US government programmes or China should go to you for
  prepublication review before it is posted**, given your background. Your earlier
  answer on prepublication review is still open.

## 11. How to run it

```
pip install -e ./common -e "./ontology[test]"
python -m hontology check            # what CI runs: the log replays, branches apply, schema.pg is current
python -m hontology query ready
python -m hontology stage my-branch verify_stats '{"finding":"radar-world","date":"2026-12-18"}'
python -m hontology diff my-branch
python -m hontology merge my-branch --role reviewer
python -m hontology export-pg        # after changing schema.py
```
