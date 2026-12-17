# Validation log: geolocate

What was checked, how, and what changed. Each pass reruns headline numbers from the real
sources, reads every citation again at its source, and checks that nothing rests on
made-up data. Claims are labelled confirmed, likely or unverified as elsewhere in the repo.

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

- OpenStreetView-5M `test.csv`: the local copy's SHA-256 (`50c1226e…fadfc`) matches the
  file Hugging Face serves today. Confirmed.
- OpenStreetView-5M is CC BY-SA 4.0 (dataset card). Confirmed.
- The test set has 210,122 images and is built from Mapillary (Astruc, Dufour, Siglidis
  et al., CVPR 2024, as cited). Confirmed.
- Mapillary blurs faces and licence plates on upload ("When you upload your images to
  our servers, we automatically process them to blur out faces and license plates",
  Mapillary privacy page). Confirmed.
- StreetCLIP is CC BY-NC 4.0 (model card). Confirmed. The docs make no licence claim for
  `openai/clip-vit-large-patch14`, whose card lists none.
- GeoCLIP is MIT (PyPI licence field). Confirmed.

**Made-up data.** `tools/check_real_data.py` finds no problems; `posts/check_claims.py`
finds none in the two drafts. Made-up values appear only in `tests/`.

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
- No made-up data outside tests.
