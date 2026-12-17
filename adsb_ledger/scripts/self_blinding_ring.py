"""Pre-registered (17 December 2026, see README, H4): does GPS jamming hide aircraft from
open flight tracking, when each day is judged from the squares around it?

    python self_blinding_ring.py

The first test (self_blinding.py) needed 200 judged positions in a square before a day
could enter, so a day when jamming silenced the square could not enter it. Here the day
is labelled jammed or clean from the pooled positions of the eight neighbouring squares,
and the square itself needs only traffic (50 flown slots). Comparison, statistic and
thresholds are otherwise the first test's.

Reads cache/cells/ (git-ignored). Writes totals and medians only to
results/self_blinding_ring.md: no square, coordinate or list of jammed places.
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import self_blinding as first  # noqa: E402  (same thresholds, EASA reading, main_country)
from hcommon import stats  # noqa: E402

HERE = Path(__file__).resolve().parent.parent
CELLS = HERE / "cache/cells"
OUT = HERE / "results/self_blinding_ring.md"
SEED = 20261218  # fixed in the README before the run
RING = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]


def ring_days(cells_dir: Path = CELLS) -> dict:
    """{(lat0, lon0): [(day, heard, flown, ring_low_share, own_nic_n), ...]} for square-days
    with enough traffic whose ring has enough judged positions."""

    out = defaultdict(list)
    for path in sorted(cells_dir.glob("*.csv")):
        day = path.stem
        rows = {(int(r["lat0"]), int(r["lon0"])): r for r in csv.DictReader(open(path))}
        for (la, lo), r in rows.items():
            heard, unheard = int(r["heard"]), int(r["unheard"])
            flown = heard + unheard
            if flown < first.MIN_FLOWN:
                continue
            n = low = 0
            for da, db in RING:
                lon = (lo + db + 180) % 360 - 180
                nb = rows.get((la + da, lon))
                if nb:
                    n += int(nb["nic_n"])
                    low += int(nb["nic_low"])
            if n >= first.MIN_NIC:
                out[(la, lo)].append((day, heard, flown, low / n, int(r["nic_n"])))
    return out


def label(days: list) -> list:
    return [(low >= first.JAMMED, heard / flown) for _, heard, flown, low, _ in days
            if low >= first.JAMMED or low <= first.CLEAN]


def main() -> None:
    days = ring_days()
    units = {k: label(v) for k, v in days.items()}
    obs, p, n = stats.within_unit_permutation(units, draws=first.DRAWS, seed=SEED,
                                              min_each=first.MIN_EACH)
    diffs = stats.unit_differences(units, min_each=first.MIN_EACH)
    if n < first.MIN_SQUARES:
        verdict = f"Inconclusive: {n} squares qualify, fewer than the {first.MIN_SQUARES} set beforehand."
    elif p < first.SUPPORT_P and obs <= first.SUPPORT_DROP:
        verdict = "Supported."
    else:
        verdict = "Not supported."

    mean = lambda xs: sum(xs) / len(xs) if xs else float("nan")
    judged = lambda d: d[3] >= first.JAMMED or d[3] <= first.CLEAN
    q = [d for k in diffs for d in days[k] if judged(d)]
    jd = sum(1 for d in q if d[3] >= first.JAMMED)
    thin = [d for d in q if d[4] < first.MIN_NIC]
    thin_j = [d[1] / d[2] for d in thin if d[3] >= first.JAMMED]
    thin_c = [d[1] / d[2] for d in thin if d[3] <= first.CLEAN]
    meas = {True: [0, 0], False: [0, 0]}
    for d in q:
        m = meas[d[3] >= first.JAMMED]
        m[1] += 1
        m[0] += d[1] >= first.MIN_HEARD_MEASURABLE and d[1] / d[2] >= 0.5
    country = first.main_country()
    inside = [d for k, d in diffs.items() if country.get(k) in first.EASA]
    outside = [d for k, d in diffs.items() if k in country and country[k] not in first.EASA]

    def fmt(values):
        if not values:
            return "none"
        neg = sum(1 for v in values if v < 0)
        return (f"{len(values)} squares, median {stats.median(values):+.3f}, "
                f"mean {mean(values):+.3f}, {neg} lower on jammed days")

    v = sorted(diffs.values())
    lines = [
        "# Does GPS jamming hide aircraft, judged from the neighbours? (pre-registered, H4)", "",
        "Rules fixed in README.md before any comparison was run. Each 1 degree square is",
        "compared with itself, as in the first test, but each day is judged jammed or clean",
        "from the pooled positions of the eight squares around it, so the square's own quiet",
        f"days can enter. A square-day needs {first.MIN_FLOWN} flown slots; its ring needs "
        f"{first.MIN_NIC} judged positions.",
        "35 sample days, 15th of each month, January 2024 to November 2026. No square is named here.", "",
        "## Primary test", "",
        f"- Squares that qualify: {n} ({jd} jammed and {len(q) - jd} clean square-days).",
        f"- Median difference in heard share, jammed minus clean: {obs:+.3f}.",
        f"- Squares lower on their jammed days: {sum(1 for x in v if x < 0)} of {n}.",
        f"- One-sided permutation p (labels shuffled within each square, {first.DRAWS} draws, seed {SEED}): {p:.4f}.",
        f"- Verdict (needs p below {first.SUPPORT_P} and a median at or below {first.SUPPORT_DROP:+.2f}): {verdict}", "",
        "## Secondary, described not tested", "",
        f"- Square-days with fewer than {first.MIN_NIC} positions of their own (days the first test "
        f"could not use): {len(thin)} of {len(q)}. Mean heard share among them: "
        f"{mean(thin_j):.3f} on {len(thin_j)} ring-jammed days, {mean(thin_c):.3f} on {len(thin_c)} ring-clean days.",
    ]
    for flag, name in ((True, "jammed"), (False, "clean")):
        a, b = meas[flag]
        lines.append(f"- Measurable on {name} days: {a} of {b} square-days ({a / b:.0%})." if b else
                     f"- Measurable on {name} days: none.")
    lines += [f"- Squares mainly in a country inside EASA's named regions: {fmt(inside)}.",
              f"- Squares mainly elsewhere: {fmt(outside)}.", "",
              "## Spread (described, not tested)", ""]
    for qq in (0.10, 0.25, 0.50, 0.75, 0.90):
        lines.append(f"- {qq:.0%} of squares at or below {v[int(qq * (len(v) - 1))]:+.3f}")
    lines.append(f"- Mean {mean(v):+.3f}.")
    lines.append("")
    OUT.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
