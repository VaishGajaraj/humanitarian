# Test H5: on jammed days, do aircraft drop out more often at cruise?

Pre-registered in ../README.md before any gap was counted. Totals and medians only.

## Primary test

- Qualifying squares: 269 (2202 jammed and 2965 clean square-days with an hour of cruise)
- Median difference in log2 gaps per cruise hour, jammed minus clean: +0.068 (a ratio of 1.05)
- Squares with a higher rate on jammed days: 139 of 269
- One-sided p (labels shuffled within squares, 5000 draws, seed 20261219): 0.0368
- Verdict: **not supported** (needed p < 0.05 and a median of at least +1.000)

## Described, not tested

- Pooled gaps per cruise hour: 0.398 on jammed square-days (25253 gaps in 63453 hours), 0.454 on clean (38437 gaps in 84740 hours)
- Squares with a difference of +1 or more (twice the rate): 25%
- Inside EASA's named regions: 144 squares, median +0.205
- Elsewhere: 125 squares, median -0.182 (withdrawn 19 Dec 2026: this group also held open-sea squares with no country; rerun pending, see `../VALIDATION.md`)
