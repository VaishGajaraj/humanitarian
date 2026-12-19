# Validation log: geolocate

This log records each check of the geolocate tool, which narrows down where in a city a
photo or video could have been filmed by matching what is visible against open map data.
Each pass reruns the headline numbers from the real sources, reads every citation again
at its source, and checks that nothing rests on invented data. Claims are labelled
confirmed, likely or unverified, as elsewhere in the repo.

## Pass 3, 19 December 2026 (code review)

**The photo, sign and text tests searched a slightly smaller circle than they judged.**
Each photo's "kinds near the truth" are taken within 150 m of its own point. But the
candidate cells are scored by features within 150 m of each cell's centre, and the
photo's point can sit up to 35 m from that centre. So a kind 120 to 150 m from the true
point could leave the true cell out of the candidates. `scripts/evaluate.py` already
widens its search by that 35 m; `photo_eval.py`, `sign_eval.py` and `text_eval.py` now do
too. The photo test's cached masks are now named by radius so old ones are not reused.
[confirmed: the mechanism]

Rerun the same day from scratch: OpenStreetView-5M's test list (a public set of street
photos with GPS) and five photo zips downloaded again from Hugging Face, fresh Overture
map boxes, both image models run again. The sample came out the same (200 photos, 90
outside their box, 110 kept, 300 calibration) and so did every model output (country
picks 46% and 36%, the photo rows). [confirmed for this run]

- **Photo test:** unchanged where it matters, 5 of 110 photos (4.5%) within ten sites.
  The best case now finds 35 of 35 (was 34) and 28 photos (25.5%, was 24.5%) within ten
  sites; the chance rows keep their counts.
- **Caption test (527 events, Bellingcat/CIR table re-downloaded):** found rose from 121
  to 128 of 221 with clues, and within ten sites from 32 (6.1%) to 34 (6.5%); names alone
  from 25 to 28 within ten sites. Conclusions unchanged: captions place few events.
- **Sign test:** not rerun. No line read off a sign matched any name in its own box, so
  a wider radius cannot change its zero counts.

The photo rerun's result files went into main with pull request 168 (a workflow change)
by mistake; this note and the README corrections came with the next one.

## Pass 2, 17 December 2026 (photo test, PR #120)

**Rerun from scratch.** The photo test was run again end to end into a fresh folder:
the same 200 photos drawn from OpenStreetView-5M's test list, fresh Overture map
downloads (release 2026-12-16.0) into an empty cache, the image models read again, and
the scoring rerun.

All three outputs (`photo_summary.csv`, `photo_clues.csv`, `PHOTO_RUN.md`) came out
byte-identical to the committed files. The headline numbers hold: 37 of 110 photos had a
clue the model could read, 5 of those were found within ten sites (4.5% of all 110),
against 0 by chance; StreetCLIP picked the right country first 46% of the time. Confirmed.

**Sources and licences, read at their pages.**

- OpenStreetView-5M `test.csv`: the local copy's SHA-256 fingerprint (`50c1226e…fadfc`)
  matches the file Hugging Face serves today. Confirmed.
- OpenStreetView-5M is CC BY-SA 4.0 (dataset card). Confirmed.
- The test set has 210,122 images and is built from Mapillary (Astruc, Dufour, Siglidis
  et al., CVPR 2024, as cited). Confirmed.
- Mapillary blurs faces and licence plates on upload ("When you upload your images to
  our servers, we automatically process them to blur out faces and license plates",
  Mapillary privacy page). Confirmed.
- StreetCLIP is CC BY-NC 4.0 (model card). Confirmed. The docs make no licence claim for
  `openai/clip-vit-large-patch14`, whose card lists none.
- GeoCLIP is MIT (PyPI licence field). Confirmed.

**Invented data.** `tools/check_real_data.py` finds no problems; `posts/check_claims.py`
finds none in the two drafts. Invented values appear only in `tests/`.

**One sentence fixed.** `results/README.md` said most photos are "from cars on main
roads, which is why major roads dominate". The test never measured how the photos were
taken. It now states what was measured: the map shows a major road within 150 m of 70%
of the true spots. The pre-registered plan text is left as written.

**Nothing retracted.**

## Pass 1, 17 December 2026 (PRs #88 and #104)

Full notes in `RETRO.md`, "Validation pass, 17 December 2026 (geolocate)".

- The caption test (#104) reproduces every row from fresh downloads.
- The first test (#88) reproduces every row with its own code (commit 67e8b4b), but not
  with current code, because #104 added eight clue kinds. Both versions are now stated,
  and the current-code tables are in `results/rerun_17dec/`. Within ten sites: 38%, 28%
  and 71% (Kharkiv, Kyiv, Mykolaiv) with current code. The conclusion does not change.
- Three survey citations were wrong and are corrected: GeoSpy's closure wording, the
  Bellingcat tool's 100 m default and 500 m maximum, and SPOT's 195 queries.
- No invented data outside tests.
