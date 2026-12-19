"""Pre-registered test H5: on jammed days, do aircraft drop out more often at cruise?

    python scripts/jamming_gaps.py

Reads cache/cells/ (day labels, test O's rule) and cache/gaps/ (scripts/day_gaps.py)
and writes results/jamming_gaps.md with totals and medians only. Rules in ../README.md.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

from hcommon.stats import median, unit_differences, within_unit_permutation

import self_blinding as first

HERE = Path(__file__).resolve().parent.parent
GAPS = HERE / "cache/gaps"
OUT = HERE / "results/jamming_gaps.md"

MIN_CRUISE_S = 3600
SUPPORT_LOG2 = 1.0
DRAWS = 5000
SEED = 20261219


def gap_days(gaps_dir: Path = GAPS) -> dict:
    """{(day, lat0, lon0): (cruise_s, gaps)}"""
    out = {}
    for path in sorted(gaps_dir.glob("*.csv")):
        for r in csv.DictReader(open(path)):
            out[(path.stem, int(r["lat0"]), int(r["lon0"]))] = (int(r["cruise_s"]), int(r["gaps"]))
    return out


def log2_rate(cruise_s: int, gaps: int) -> float:
    return math.log2((gaps + 0.5) / (cruise_s / 3600.0))


def units(cells_dir: Path = first.CELLS, gaps_dir: Path = GAPS) -> dict:
    """{square: [(jammed?, log2 gap rate, cruise_s, gaps)]} for labelled square-days with
    at least an hour of cruise."""
    g = gap_days(gaps_dir)
    out = {}
    for key, days in first.square_days(cells_dir).items():
        rows = []
        for day, _heard, _flown, low in days:
            if not (low >= first.JAMMED or low <= first.CLEAN):
                continue
            s, n = g.get((day, *key), (0, 0))
            if s < MIN_CRUISE_S:
                continue
            rows.append((low >= first.JAMMED, log2_rate(s, n), s, n))
        if rows:
            out[key] = rows
    return out


def main() -> None:
    u = units()
    obs = {k: [(j, -v) for j, v, _, _ in rows] for k, rows in u.items()}
    neg_med, p, n_sq = within_unit_permutation(obs, draws=DRAWS, seed=SEED, min_each=first.MIN_EACH)
    med = -neg_med
    diffs = {k: -d for k, d in unit_differences(obs, min_each=first.MIN_EACH).items()}
    qual = {k: u[k] for k in diffs}
    js = sum(s for rows in qual.values() for j, _, s, _ in rows if j)
    jg = sum(n for rows in qual.values() for j, _, _, n in rows if j)
    cs = sum(s for rows in qual.values() for j, _, s, _ in rows if not j)
    cg = sum(n for rows in qual.values() for j, _, _, n in rows if not j)
    nj = sum(1 for rows in qual.values() for r in rows if r[0])
    nc = sum(1 for rows in qual.values() for r in rows if not r[0])
    country = first.main_country()
    inside = [d for k, d in diffs.items() if country.get(k) in first.EASA]
    # Open-sea squares have no country: leave them out of both groups, as self_blinding.py does.
    outside = [d for k, d in diffs.items() if k in country and country[k] not in first.EASA]
    if n_sq < first.MIN_SQUARES:
        verdict = "inconclusive (fewer than 20 qualifying squares)"
    elif p < first.SUPPORT_P and med >= SUPPORT_LOG2:
        verdict = "supported"
    else:
        verdict = "not supported"

    def rate(g, s):
        return g / (s / 3600.0) if s else float("nan")

    def share_ge(vals, x):
        return sum(1 for v in vals if v >= x) / len(vals) if vals else float("nan")

    lines = [
        "# Test H5: on jammed days, do aircraft drop out more often at cruise?",
        "",
        "Pre-registered in ../README.md before any gap was counted. Totals and medians only.",
        "",
        "## Primary test",
        "",
        f"- Qualifying squares: {n_sq} ({nj} jammed and {nc} clean square-days with an hour of cruise)",
        f"- Median difference in log2 gaps per cruise hour, jammed minus clean: {med:+.3f}"
        f" (a ratio of {2 ** med:.2f})",
        f"- Squares with a higher rate on jammed days: {sum(1 for d in diffs.values() if d > 0)} of {n_sq}",
        f"- One-sided p (labels shuffled within squares, {DRAWS} draws, seed {SEED}): {p:.4f}",
        f"- Verdict: **{verdict}** (needed p < 0.05 and a median of at least +1.000)",
        "",
        "## Described, not tested",
        "",
        f"- Pooled gaps per cruise hour: {rate(jg, js):.3f} on jammed square-days ({jg} gaps in"
        f" {js / 3600:.0f} hours), {rate(cg, cs):.3f} on clean ({cg} gaps in {cs / 3600:.0f} hours)",
        f"- Squares with a difference of +1 or more (twice the rate): {share_ge(list(diffs.values()), 1.0):.0%}",
        f"- Inside EASA's named regions: {len(inside)} squares, median {median(inside):+.3f}",
        f"- Elsewhere: {len(outside)} squares, median {median(outside):+.3f}",
    ]
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
