# Validation log: manifesto, access ledger and flight ledger

Covers `MANIFESTO.md`, `access_ledger/` and `adsb_ledger/`. Each pass reruns numbers from
the real sources, re-reads citations, and checks for made-up data. Earlier pass: 17 Dec
2026 morning, pull request 114 (11 citation fixes; see `RETRO.md`).

## 17 December 2026, evening

Asked for after the second jamming test (pull request 125) merged.

**Numbers rerun**
- Downloaded adsb.lol's archive for 2026-03-15 again (one of the days the big jammed-day
  dips fall on) and recounted it with `scripts/day_cells.py`: byte-identical to the stored
  count (13,289 squares). The morning pass did the same for 2025-06-15.
- Rebuilt `aggregate.py`, `overlap_radar.py`, `jamming_check.py`, `self_blinding.py` and
  `self_blinding_ring.py` from the stored counts: every output file unchanged.
- Recomputed the manifesto's flight line from `results/ledger.csv`: crisis countries'
  measurable share of flown land ranges 7.1% to 14.7% by quarter, the EU, Norway and
  Iceland 84.1% to 93.1%; Sudan, Ethiopia, Afghanistan and Nigeria measure zero in
  2026 Q3. Matches "7 to 15%", "84 to 93%" and "none at all".
- Finding P's figures match `results/self_blinding_ring.md` as regenerated.

**Citations**
- Every URL in the four files was requested (65). This session's network blocks most
  news hosts, so reachability was checked through a fetch tool's copies instead.
- Fixed: the manifesto's footnote 10 called Bloomberg's line a quote from a Planet
  spokesperson. Bloomberg reports it in its own words ("The spokesperson says the US
  government, as well as some foreign governments and commercial users, still had
  unrestricted access to war imagery"). Footnote 10 and access row 15 now say it is
  Bloomberg's report.
- Fixed: ESA's Sentinel-1 observation scenario page (manifesto footnote 4, access row
  18a) returns 404 as of today. Its quoted wording ("on a best effort basis and with lower
  priority") was confirmed in a stored copy; ESA's High Level Operations Plan (issue 3.1)
  does not carry that sentence. Both citations now note the 404. Archive.org is blocked
  here, so no public copy link was added.
- Rechecked and holding: the Stanford GPS Lab paper (Lo et al.) names the six authors as
  cited and puts the India and Pakistan quiet stretch of late April to early May 2025
  down to aircraft avoiding the fighting, as the manifesto says.

**Made-up data**
- `tools/check_real_data.py`: 0 problems. `posts/check_claims.py`: 0 problems.
- Only test files hold made-up counts. The random draws in `hcommon.stats` are seeded
  shuffles of real values for permutation tests, not generated data.
- No draft in `posts/` cites the flight or access work.
