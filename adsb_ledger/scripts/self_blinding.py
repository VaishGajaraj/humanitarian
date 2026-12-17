"""Pre-registered (17 December 2026, see README): does GPS jamming hide aircraft from open
flight tracking itself?

    python self_blinding.py

When an aircraft's satellite position is jammed, its ADS-B broadcasts first lose
integrity (NIC falls) and can then stop carrying a position. If that happens, open flight
tracking goes quiet exactly where interference is strongest, and the "flown but unheard"
gaps in this ledger grow there. The test compares each 1 degree square with itself: its
share of flown slots heard on days when many of its airborne positions had low integrity,
against the same square on days when almost none did. Comparing a square with itself
keeps the receivers near it, the routes over it and the terrain out of the comparison.

Reads the per-square day counts in cache/cells/ (git-ignored). Writes only totals and
medians to results/self_blinding.md: no square, no coordinate and no list of jammed
places, because a map of where integrity drops is a map of where emitters are.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

from hcommon import stats

HERE = Path(__file__).resolve().parent.parent
CELLS = HERE / "cache/cells"
SQUARES = HERE / "cache/squares.csv"
OUT = HERE / "results/self_blinding.md"

# Fixed before any square-day was compared (README, "Pre-registered test: does jamming
# hide aircraft?").
MIN_FLOWN = 50        # heard plus unheard slots in the square that day
MIN_NIC = 200         # airborne direct ADS-B positions with a NIC value that day
JAMMED = 0.10         # low-NIC share at or above this: a jammed day
CLEAN = 0.02          # low-NIC share at or below this: a clean day
MIN_EACH = 3          # jammed and clean days a square needs
MIN_SQUARES = 20      # fewer qualifying squares than this: inconclusive
SUPPORT_P = 0.05
SUPPORT_DROP = -0.02  # median heard-share difference at or below this
DRAWS = 5000
SEED = 20261217
MIN_HEARD_MEASURABLE = 8  # the ledger's own measurability rule
EASA = set("EST LVA LTU POL FIN SWE DNK DEU RUS UKR ROU BGR TUR GEO MDA CYP CYN ISR LBN "
           "SYR EGY LBY GRC MLT TUN DZA MAR PSE IRQ IRN JOR SAU KWT ARE QAT BHR OMN YEM "
           "NOR ISL".split())  # same reading of EASA SIB 2022-02R4's regions as jamming_check.py


def square_days(cells_dir: Path = CELLS) -> dict:
    """{(lat0, lon0): [(day, heard, flown, low_share), ...]} for square-days that pass
    the traffic and NIC minimums."""

    out = defaultdict(list)
    for path in sorted(cells_dir.glob("*.csv")):
        day = path.stem
        for r in csv.DictReader(open(path)):
            heard, unheard = int(r["heard"]), int(r["unheard"])
            nic_n, nic_low = int(r["nic_n"]), int(r["nic_low"])
            flown = heard + unheard
            if flown >= MIN_FLOWN and nic_n >= MIN_NIC:
                out[(int(r["lat0"]), int(r["lon0"]))].append((day, heard, flown, nic_low / nic_n))
    return out


def label(days: list) -> list:
    """(jammed?, heard share) for a square's jammed and clean days; others dropped."""

    return [(low >= JAMMED, heard / flown) for _, heard, flown, low in days
            if low >= JAMMED or low <= CLEAN]


def main_country(squares_csv: Path = SQUARES) -> dict:
    best = {}
    for r in csv.DictReader(open(squares_csv)):
        key = (int(r["lat0"]), int(r["lon0"]))
        if key not in best or float(r["frac"]) > best[key][1]:
            best[key] = (r["iso3"], float(r["frac"]))
    return {k: v[0] for k, v in best.items()}


def main() -> None:
    days = square_days()
    units = {k: label(v) for k, v in days.items()}
    obs, p, n = stats.within_unit_permutation(units, draws=DRAWS, seed=SEED, min_each=MIN_EACH)
    diffs = stats.unit_differences(units, min_each=MIN_EACH)
    if n < MIN_SQUARES:
        verdict = f"Inconclusive: {n} squares qualify, fewer than the {MIN_SQUARES} set beforehand."
    elif p < SUPPORT_P and obs <= SUPPORT_DROP:
        verdict = "Supported."
    else:
        verdict = "Not supported."

    # Secondary 1: jammed and clean days from the same calendar year only.
    same_year = []
    for k in diffs:
        per_year = defaultdict(list)
        for day, heard, flown, low in days[k]:
            if low >= JAMMED or low <= CLEAN:
                per_year[day[:4]].append((low >= JAMMED, heard / flown))
        yd = stats.unit_differences(dict(per_year), min_each=2)
        if yd:
            same_year.append(sum(yd.values()) / len(yd))

    # Secondary 2: how often a square-day is measurable, jammed against clean.
    meas = {True: [0, 0], False: [0, 0]}
    for k in diffs:
        for _, heard, flown, low in days[k]:
            if low >= JAMMED or low <= CLEAN:
                m = meas[low >= JAMMED]
                m[1] += 1
                m[0] += heard >= MIN_HEARD_MEASURABLE and heard / flown >= 0.5

    # Secondary 3: inside and outside EASA's named regions (by the square's main country).
    country = main_country()
    inside = [d for k, d in diffs.items() if country.get(k) in EASA]
    outside = [d for k, d in diffs.items() if k in country and country[k] not in EASA]

    def fmt(values):
        if not values:
            return "none"
        neg = sum(1 for v in values if v < 0)
        return f"{len(values)} squares, median {stats.median(values):+.3f}, {neg} lower on jammed days"

    jd = sum(1 for k in diffs for d in days[k] if d[3] >= JAMMED)
    cd = sum(1 for k in diffs for d in days[k] if d[3] <= CLEAN)
    lines = [
        "# Does GPS jamming hide aircraft from open flight tracking? (pre-registered)", "",
        "Rules fixed in README.md before any comparison was run. Each 1 degree square is",
        "compared with itself: share of flown slots heard on jammed days (low-NIC share at",
        f"least {JAMMED:.0%}) minus on clean days (at most {CLEAN:.0%}), with at least",
        f"{MIN_FLOWN} flown slots and {MIN_NIC} airborne NIC positions that day, and at least",
        f"{MIN_EACH} days of each kind. 35 sample days, 15th of each month, January 2024 to",
        "November 2026. No square is named here.", "",
        "## Primary test", "",
        f"- Squares that qualify: {n} ({jd} jammed and {cd} clean square-days).",
        f"- Median difference in heard share, jammed minus clean: {obs:+.3f}.",
        f"- Squares lower on their jammed days: {sum(1 for v in diffs.values() if v < 0)} of {n}.",
        f"- One-sided permutation p (labels shuffled within each square, {DRAWS} draws, seed {SEED}): {p:.4f}.",
        f"- Verdict (needs p below {SUPPORT_P} and a median at or below {SUPPORT_DROP:+.2f}): {verdict}", "",
        "## Secondary, described not tested", "",
        f"- Same year only (jammed and clean days from one calendar year, at least 2 each): {fmt(same_year)}.",
    ]
    for flag, name in ((True, "jammed"), (False, "clean")):
        a, b = meas[flag]
        lines.append(f"- Measurable on {name} days: {a} of {b} square-days ({a / b:.0%})." if b else
                     f"- Measurable on {name} days: none.")
    lines += [f"- Squares mainly in a country inside EASA's named regions: {fmt(inside)}.",
              f"- Squares mainly elsewhere: {fmt(outside)}.", "",
              "## Added after the result was seen (not part of the test)", "",
              "Most squares are heard in full every day, so their difference is near zero",
              "whatever happens, and the median sits on them. The spread shows where the",
              "change is. Differences in heard share, jammed minus clean, across the",
              "qualifying squares:", ""]
    v = sorted(diffs.values())
    for q in (0.10, 0.25, 0.50, 0.75, 0.90):
        lines.append(f"- {q:.0%} of squares at or below {v[int(q * (len(v) - 1))]:+.3f}")
    mean = lambda xs: sum(xs) / len(xs) if xs else float("nan")
    lines += [f"- Mean {mean(v):+.3f}; inside EASA's regions mean {mean(inside):+.3f} "
              f"(median {stats.median(inside):+.3f}), elsewhere {mean(outside):+.3f}.", ""]

    # Which days the large dips fall on, and how the mean moves without them.
    big = [k for k, d in diffs.items() if d <= -0.05]
    per_day = defaultdict(int)
    for k in big:
        for day, _, _, low in days[k]:
            if low >= JAMMED:
                per_day[day] += 1
    top = sorted(per_day, key=per_day.get, reverse=True)[:4]

    def mean_without(skip):
        u = {k: [(low >= JAMMED, h / f) for day, h, f, low in days[k]
                 if day not in skip and (low >= JAMMED or low <= CLEAN)] for k in days}
        return mean(list(stats.unit_differences(u, min_each=MIN_EACH).values()))

    loo = [mean_without({d}) for d in sorted({d[0] for k in days for d in days[k]})]
    lines += [f"- Squares at or below -0.05: {len(big)}. Their jammed days fall most often on "
              + ", ".join(f"{d} ({per_day[d]})" for d in top) + ".",
              f"- Leaving out any one sample day, the mean ranges from {min(loo):+.3f} to {max(loo):+.3f}; "
              f"leaving out those four days together, {mean_without(set(top)):+.3f}.", ""]

    # The entry rule's cost: days with traffic but too few positions to judge.
    dropped = weak = 0
    for path in sorted(CELLS.glob("*.csv")):
        for r in csv.DictReader(open(path)):
            k = (int(r["lat0"]), int(r["lon0"]))
            heard, flown = int(r["heard"]), int(r["heard"]) + int(r["unheard"])
            if k in diffs and flown >= MIN_FLOWN and int(r["nic_n"]) < MIN_NIC:
                dropped += 1
                weak += heard / flown < 0.9
    lines += [f"- In the qualifying squares, {dropped} square-days had traffic but fewer than {MIN_NIC} "
              f"positions to judge and were left out by the entry rule; {weak} of them had under 90% of "
              "flown slots heard. Those are the days jamming could have silenced most, so this test "
              "cannot rule out open tracking going blind where jamming is worst.", ""]
    OUT.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
