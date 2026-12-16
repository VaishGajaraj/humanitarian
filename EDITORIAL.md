# Editorial plan

How the work in this repository becomes posts on Vaish's Substack. Drafts live in
`posts/drafts/` until he reads the full text and decides to publish. Nothing here
is published automatically.

## The niche

**Proposed line:** *I test whether free satellite data can really document harm to
civilians, in the open, with code you can rerun, and I report it when it fails.*

Khthon investigates events: a grave, a village, a viral claim. This work
investigates the instruments. Its subject is the tool an investigator would reach
for, tested against harm that others have already confirmed. That makes it a
neighbour to Khthon, not a copy, and its findings are useful to Khthon, Yale's
Humanitarian Research Lab, the Centre for Information Resilience and anyone else who
has to decide whether to trust a radar image or an NDVI map.

What sets it apart:

- **Methods are the story.** Each post answers "does this work, where, and when does
  it fail?"
- **Pre-registered.** Thresholds and success tests are written down before any real
  data is looked at, and posts say so.
- **Rerunnable.** Every number links to code in this repository that a reader can
  run.
- **Negative results get posts.** A free data source that fails in the rainy season
  is a finding worth publishing.

## What to borrow from Khthon

Read from Khthon's site and its Suakin piece (December 2026).

- **Structure.** A short content note, a concrete opening, context, the claim or
  question, the evidence step by step with figures, limits, and a closing position.
  Footnotes for every source, with access dates.
- **Confidence language.** Firm but hedged: "almost certainly", "most likely",
  "probable". Here that maps onto the repository's labels: confirmed, likely,
  unverified, stated in the text next to the claim.
- **Limits stated in the body**, not buried: what cannot be seen from above, what
  was not checked, who was not asked.
- **Restraint.** No sensational framing of real atrocities, and a closing ask to
  verify before sharing.

## Rules for every post

- No coordinates, no maps of villages, camps or people, and no new detections.
  Aggregates and methods only.
- Every factual claim carries its label and a footnote.
- Simulated results are called simulated in the same sentence as the number.
- Written in Vaish's voice: first person, plain words, real paragraphs of varied
  length, no em dashes, signed "V.".
- Nothing about his other professional work.

## Post ideas, soonest first

### 1. Before I look: can free radar see a burned village? (draft ready)

- **Draft:** `posts/drafts/01-before-i-look.md`.
- **Question.** Can free radar confirm the village burnings that optical monitors
  have documented in Darfur, including in the rainy season when clouds block them?
- **Evidence.** The novelty check, the pre-registration, and the simulated run.
- **Honest to claim now.** That the test exists, what it will measure, what would
  count as success or failure, and what a simulation suggests (labelled as such).
- **Not yet.** Anything about how radar performs on real Sudanese villages.
- **Safety.** No locations. Names only the published Yale report used as ground
  truth.

### 2. Thatch doesn't echo

- **Question.** Why are rural Darfur villages hard for C-band radar, and why might
  L-band do better?
- **Evidence.** Radar physics (double bounce from walls, little return from grass
  roofs), and the simulation's finding that missed villages were the dim, thatched
  ones. A figure from simulated data, never from real imagery of a real village.
- **Honest to claim now.** The physical argument and the simulated pattern.
- **Not yet.** That real thatched villages behave this way.
- **Safety.** No real imagery of named places.

### 3. Does NISAR even look at Sudan? (after one script runs on his machine)

- **Question.** How often do Sentinel-1 and NASA's new NISAR satellite pass over
  Darfur and Kordofan, month by month, and where are the gaps?
- **Evidence.** `coverage_probe.py` output: scene counts by state and month.
- **Honest to claim once run.** Counts of what the archive holds, confirmed from the
  archive's own search.
- **Safety.** State-level only.

### 4. The first real score (after footprints, controls and the Sentinel-1 run)

- **Question.** Did Sentinel-1 separate the 41 razed communities from control
  villages in the 2024 dry season, at the pre-registered bar (AUC of at least 0.70)?
- **Evidence.** The aggregate summary the scoring script prints, nothing per site.
- **Honest to claim.** The pre-registered test passed or failed, with its numbers
  and limits. A failure gets the same post.
- **Safety.** Aggregates only; groups of fewer than five sites are withheld by the
  code.

### 5. Were the fields planted? (after roadmap avenue 1 is built)

- **Question.** Did rain-fed farmland in Darfur and Kordofan go unplanted in the war's
  rainy seasons, seen through cloud by radar?
- **Evidence.** Locality-level planted-area estimates against a pre-war baseline,
  checked against FEWS NET and FAO assessments.
- **Honest to claim.** Only what survives a pre-registered test against known
  harvest outcomes.
- **Safety.** Locality aggregates; no field maps.

### 6. A viral claim, through radar (when one comes up)

- **Question.** When a satellite claim about Sudan spreads, what can free radar add
  or rule out?
- **Evidence.** The claims ledger (roadmap avenue 3) and whatever the instruments
  can honestly say.
- **Safety.** Same rules; check that the claim's location is already public before
  discussing it, and never add precision to it.

## Format

Substack posts of 900 to 1,500 words, with two or three figures. A short series
name keeps them together; a working name is "Field Test".
