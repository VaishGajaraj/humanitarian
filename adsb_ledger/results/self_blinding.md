# Does GPS jamming hide aircraft from open flight tracking? (pre-registered)

Rules fixed in README.md before any comparison was run. Each 1 degree square is
compared with itself: share of flown slots heard on jammed days (low-NIC share at
least 10%) minus on clean days (at most 2%), with at least
50 flown slots and 200 airborne NIC positions that day, and at least
3 days of each kind. 35 sample days, 15th of each month, January 2024 to
November 2026. No square is named here.

## Primary test

- Squares that qualify: 284 (2334 jammed and 3108 clean square-days).
- Median difference in heard share, jammed minus clean: -0.000.
- Squares lower on their jammed days: 142 of 284.
- One-sided permutation p (labels shuffled within each square, 5000 draws, seed 20261217): 0.0018.
- Verdict (needs p below 0.05 and a median at or below -0.02): Not supported.

## Secondary, described not tested

- Same year only (jammed and clean days from one calendar year, at least 2 each): 237 squares, median -0.000, 120 lower on jammed days.
- Measurable on jammed days: 2310 of 2334 square-days (99%).
- Measurable on clean days: 3096 of 3108 square-days (100%).
- Squares mainly in a country inside EASA's named regions: 150 squares, median -0.011, 98 lower on jammed days.
- Squares mainly elsewhere: 116 squares, median +0.000, 27 lower on jammed days.

## Added after the result was seen (not part of the test)

Most squares are heard in full every day, so their difference is near zero
whatever happens, and the median sits on them. The spread shows where the
change is. Differences in heard share, jammed minus clean, across the
qualifying squares:

- 10% of squares at or below -0.126
- 25% of squares at or below -0.052
- 50% of squares at or below -0.000
- 75% of squares at or below +0.000
- 90% of squares at or below +0.003
- Mean -0.032; inside EASA's regions mean -0.048 (median -0.011), elsewhere +0.002.

- Squares at or below -0.05: 73. Their jammed days fall most often on 2026-03-15 (43), 2026-05-15 (42), 2025-08-15 (37), 2025-06-15 (36).
- Leaving out any one sample day, the mean ranges from -0.034 to -0.026; leaving out those four days together, -0.021.

- In the qualifying squares, 324 square-days had traffic but fewer than 200 positions to judge and were left out by the entry rule; 255 of them had under 90% of flown slots heard. Those are the days jamming could have silenced most, so this test cannot rule out open tracking going blind where jamming is worst.
