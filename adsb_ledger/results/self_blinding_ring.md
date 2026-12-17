# Does GPS jamming hide aircraft, judged from the neighbours? (pre-registered, H4)

Rules fixed in README.md before any comparison was run. Each 1 degree square is
compared with itself, as in the first test, but each day is judged jammed or clean
from the pooled positions of the eight squares around it, so the square's own quiet
days can enter. A square-day needs 50 flown slots; its ring needs 200 judged positions.
35 sample days, 15th of each month, January 2024 to November 2026. No square is named here.

## Primary test

- Squares that qualify: 293 (2157 jammed and 2578 clean square-days).
- Median difference in heard share, jammed minus clean: +0.000.
- Squares lower on their jammed days: 138 of 293.
- One-sided permutation p (labels shuffled within each square, 5000 draws, seed 20261218): 0.9382.
- Verdict (needs p below 0.05 and a median at or below -0.02): Not supported.

## Secondary, described not tested

- Square-days with fewer than 200 positions of their own (days the first test could not use): 425 of 4735. Mean heard share among them: 0.327 on 180 ring-jammed days, 0.260 on 245 ring-clean days.
- Measurable on jammed days: 2006 of 2157 square-days (93%).
- Measurable on clean days: 2370 of 2578 square-days (92%).
- Squares mainly in a country inside EASA's named regions: 157 squares, median -0.011, mean -0.058, 92 lower on jammed days.
- Squares mainly elsewhere: 94 squares, median +0.000, mean +0.024, 15 lower on jammed days.

## Spread (described, not tested)

- 10% of squares at or below -0.233
- 25% of squares at or below -0.066
- 50% of squares at or below +0.000
- 75% of squares at or below +0.001
- 90% of squares at or below +0.008
- Mean -0.042.
