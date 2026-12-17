"""Roll the per-day square counts up to a ledger per country per quarter.

    python aggregate.py

Reads cache/cells/*.csv (git-ignored: per-square counts are not published) and cache/squares.csv (from country_squares.py) and writes
results/ledger.csv and results/tests.md. The rules below were written down in
../README.md before any sample day was counted, and are not to be tuned to the result.
"""
from __future__ import annotations

import csv
import statistics
from collections import defaultdict
from pathlib import Path

from coverage_ledger import load_squares, load_watchlist, quarter_of

HERE = Path(__file__).resolve().parent.parent
PER_DAY = 8          # heard aircraft-slots per sample day a square needs to be measurable
HEARD_SHARE = 0.5    # and at least this share of its flown slots must be heard
EU27 = set("AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT "
           "NLD POL PRT ROU SVK SVN ESP SWE".split())
COPERNICUS = EU27 | {"NOR", "ISL"}


def main() -> None:
    squares, land = load_squares(HERE / "cache/squares.csv")
    per_q = defaultdict(lambda: defaultdict(lambda: [0, 0, 0, 0]))
    days = defaultdict(int)
    for f in sorted((HERE / "cache/cells").glob("*.csv")):
        q = quarter_of(f.stem)
        days[q] += 1
        for r in csv.DictReader(open(f)):
            acc = per_q[q][(int(r["lat0"]), int(r["lon0"]))]
            acc[0] += int(r["heard"])
            acc[1] += int(r["unheard"])
            acc[2] += int(r["nic_n"])
            acc[3] += int(r["nic_low"])
    rows = []
    for q in sorted(per_q):
        tot = defaultdict(lambda: [0.0, 0.0, 0, 0, 0, 0])
        for key, (h, u, nn, nl) in per_q[q].items():
            if key not in squares or h + u == 0:
                continue
            measurable = h >= PER_DAY * days[q] and h / (h + u) >= HEARD_SHARE
            # NIC counts are shared out by the share of the square's area each country
            # holds, so a country touching a corner of a busy square does not get all of it.
            for iso, a, frac in squares[key]:
                t = tot[iso]
                t[0] += a
                if measurable:
                    t[1] += a
                    t[4] += nn * frac
                    t[5] += nl * frac
                t[2] += h
                t[3] += u
        for iso in sorted(land):
            t = tot.get(iso, [0.0, 0.0, 0, 0, 0, 0])
            rows.append({
                "iso3": iso, "quarter": q, "days": days[q], "land_km2": round(land[iso]),
                "flown_km2": round(t[0]), "measurable_km2": round(t[1]),
                "heard_slots": t[2], "unheard_slots": t[3],
                "nic_n_measurable": round(t[4]), "nic_low_measurable": round(t[5]),
            })
    out = HERE / "results/ledger.csv"
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    tests(rows)


def share(r):
    return r["measurable_km2"] / r["flown_km2"] if r["flown_km2"] else None


def tests(rows) -> None:
    watch = load_watchlist()
    lines = ["# Pre-registered tests", "", "Computed by scripts/aggregate.py from results/ledger.csv. "
             "Rules and thresholds are in ../README.md and were fixed before counting.", ""]
    crisis = [r for r in rows if r["iso3"] in watch and r["flown_km2"] > 0]
    s = [share(r) for r in crisis]
    below = sum(1 for x in s if x < 0.5)
    med = statistics.median(s) if s else float("nan")
    lines += ["## H1. Crisis countries: is most flown land unmeasurable?", "",
              f"Country-quarters with any flown land: {len(s)}, across the {len(watch)} INFORM High or Very High countries and {len({r["quarter"] for r in rows})} quarters.",
              f"Median share of flown land that is measurable: {med:.2f}.",
              f"Country-quarters below half: {below} of {len(s)}.",
              f"Result: {'supported' if med < 0.5 else 'not supported'} (supported if the median is below 0.50).", ""]
    eu = [r for r in rows if r["iso3"] in COPERNICUS and r["flown_km2"] > 0]
    worst = min(eu, key=share) if eu else None
    ok = all(share(r) >= 0.9 for r in eu)
    lines += ["## H2. Copernicus countries: is nearly all flown land measurable every quarter?", "",
              f"Country-quarters: {len(eu)}. Lowest: {worst['iso3']} {worst['quarter']} at {share(worst):.2f}." if worst else "None.",
              f"Result: {'supported' if ok else 'not supported'} (supported if every one is 0.90 or more).", ""]
    lines += ["## Crisis countries, latest full quarter", "",
              "| Country | Quarter | Flown share of land | Measurable share of flown |", "|---|---|---|---|"]
    full = sorted({r["quarter"] for r in rows if r["days"] == 3})
    if full:
        last = full[-1]
        for r in sorted((r for r in rows if r["iso3"] in watch and r["quarter"] == last),
                        key=lambda r: (share(r) if share(r) is not None else -1)):
            fl = r["flown_km2"] / r["land_km2"] if r["land_km2"] else 0
            sh = share(r)
            lines.append(f"| {watch[r['iso3']]} | {last} | {fl:.2f} | {'none flown' if sh is None else f'{sh:.2f}'} |")
    (HERE / "results/tests.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
