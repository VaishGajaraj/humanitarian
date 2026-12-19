# Validation log: manifesto, access ledger and flight ledger

Covers `MANIFESTO.md`, `access_ledger/` and `adsb_ledger/`. This log records each time
the numbers were rerun from the real sources, the citations re-read, and the work checked
for invented data. Earlier pass: 17 Dec 2026 morning, pull request 114 (11 citation
fixes; see `RETRO.md`).

The flight ledger uses open flight-tracking data: planes broadcast their GPS position by
radio, with a trust score (NIC) that drops when GPS is jammed. "H5", "finding O" and
similar names refer to the tests and findings in `results/FINDINGS.md`. A p-value is the
chance of a result this strong if there were no real effect.

## 19 December 2026, reruns on the archive downloaded again

All 35 sample days were downloaded again from adsb.lol's public archive and recounted,
both the heard slots (`scripts/day_cells.py`) and the cruise gaps (`scripts/day_gaps.py`).
Three gap days broke mid-download and were fetched again. Every result file then rebuilt
byte-identical to the committed one (`self_blinding.md`, `self_blinding_ring.md`,
`ledger.csv`, `jamming_check.md`, `overlap_radar.md`), apart from the one line the code
review changed: [confirmed]

- **H5's "elsewhere" line, land only:** 107 squares, median -0.272 (was 125 squares and
  -0.182 with 18 open-sea squares in). Inside the regions named by EASA (the European
  Union Aviation Safety Agency), unchanged: 144, +0.205. The headline (1.05 times, p
  0.037, not supported) is unchanged.
- **Finding O's p:** no square's difference was float noise (tiny rounding errors in the
  computer's arithmetic): none between 0 and 1e-12; 34 exactly zero. The median is a real
  -0.0000015, between the 142nd and 143rd squares, so p 0.0018 measures a real tilt, as
  `FINDINGS.md` says. Finding P unchanged.

## 19 December 2026, code review

A review of the flight scripts and the shared statistics found two things. Neither
changes a verdict.

- **Finding H5's "elsewhere" line counted open sea.** `scripts/jamming_gaps.py` put every
  square without a country into "elsewhere", including open-sea squares over the Black
  Sea, the Baltic and the eastern Mediterranean, which are among EASA's named jamming
  regions. 144 inside plus 125 elsewhere is all 269 squares; `self_blinding.py` already
  left sea squares out (150 plus 116 of 284). Fixed to match. The "elsewhere -0.182"
  in `results/jamming_gaps.md` and `FINDINGS.md` is therefore not a land-only figure and
  is withdrawn until the stored gap counts (`cache/gaps/`, not in this session) are
  rerun. The headline (1.05 times, p 0.037, not supported) does not use this split.
  [confirmed: the code path; the corrected figure is not yet computed]
- **Float noise at a median of zero.** The within-square permutation test (which
  shuffles jammed and clean labels within each square) compares medians of per-square
  differences, and most squares sit at a difference of zero. Averages of the same values
  in another order can differ by about 1e-17, which can turn a true zero into a tiny
  negative and move the median and the p-value with it. Finding O's median is printed
  -0.000 and its p 0.0018 with 142 of 284 squares lower, so its p may partly measure
  this. `hcommon.stats.unit_differences` now rounds to 12 decimal places, so a true zero
  is exactly zero. Finding O's verdict cannot flip (it needs a median at or below -0.02),
  and P's cannot either (median +0.000, p 0.94). Both p-values need a rerun on the stored
  day counts (`cache/cells/`, not in this session). [likely]
- The two climate permutation p-values (`permutation_within`, `period_permutation`) now
  count the observed order as one draw, so p is never exactly 0. That is a shift of at
  most 1/1,001 against what is in the climate results. No climate verdict is near that
  line.

## 17 December 2026, evening

Asked for after the second jamming test (pull request 125) merged.

**Numbers rerun**
- Downloaded adsb.lol's archive for 2026-03-15 again (one of the days the big jammed-day
  dips fall on) and recounted it with `scripts/day_cells.py`: byte-identical to the
  stored count (13,289 squares). The morning pass did the same for 2025-06-15.
- Rebuilt `aggregate.py`, `overlap_radar.py`, `jamming_check.py`, `self_blinding.py` and
  `self_blinding_ring.py` from the stored counts: every output file unchanged.
- Recomputed the manifesto's flight line from `results/ledger.csv`: crisis countries'
  measurable share of flown land ranges 7.1% to 14.7% by quarter, the EU, Norway and
  Iceland 84.1% to 93.1%; Sudan, Ethiopia, Afghanistan and Nigeria measure zero in
  2026 Q3. This matches "7 to 15%", "84 to 93%" and "none at all".
- Finding P's figures match `results/self_blinding_ring.md` as regenerated.

**Citations**
- Every URL in the four files was requested (65). This session's network blocks most
  news hosts, so reachability was checked through a fetch tool's copies instead.
- Fixed: the manifesto's footnote 10 called Bloomberg's line a quote from a Planet
  spokesperson. Bloomberg reports it in its own words ("The spokesperson says the US
  government, as well as some foreign governments and commercial users, still had
  unrestricted access to war imagery"). Footnote 10 and access row 15 now say it is
  Bloomberg's report.
- Fixed: the European Space Agency's (ESA's) Sentinel-1 observation scenario page (manifesto footnote 4, access row
  18a) returns 404 (page not found) as of today. Its quoted wording ("on a best effort
  basis and with lower priority") was confirmed in a stored copy; ESA's High Level
  Operations Plan (issue 3.1) does not carry that sentence. Both citations now note the
  404. Archive.org is blocked here, so no public copy link was added.
- Rechecked and holding: the Stanford GPS Lab paper (Lo et al.) names the six authors as
  cited and puts the India and Pakistan quiet stretch of late April to early May 2025
  down to aircraft avoiding the fighting, as the manifesto says.

**Invented data check**
- `tools/check_real_data.py`: 0 problems. `posts/check_claims.py`: 0 problems.
- Only test files hold invented counts. The random draws in `hcommon.stats` are seeded
  shuffles of real values for permutation tests, not generated data.
- No draft in `posts/` cites the flight or access work.
