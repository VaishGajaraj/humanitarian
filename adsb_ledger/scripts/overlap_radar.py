"""Descriptive, not pre-registered: which crisis countries were dark to free radar and to
open flight tracking in the same quarter?

    python overlap_radar.py

Joins two ledgers this repo already publishes, for the quarters both cover
(2024 Q1 to 2026 Q3):

- ../gapwatch/ledger/ledger.csv: per crisis country and quarter, the share of the
  country's 0.25 degree cells that Sentinel-1 radar looked at fewer than 3 times
  (gapwatch's own minimum, one look a month).
- results/ledger.csv: per country and quarter, how much land open flight tracking
  (adsb.lol) could judge for GPS interference.

Both sides use the same yardstick: the share of the whole country that is dark.
A country counts as dark to radar when 25% or more of it fell below the radar
minimum (gapwatch's own RADAR_DARK threshold). It counts as dark to flight tracking
when 25% or more of its land was not measurable, whether because nothing flew there
or because what flew was not heard. "Dark to both" needs both in the same quarter.
A stricter reading, 50% on both sides, is reported beside it.

These thresholds were chosen to match gapwatch's existing rule, not tuned to this
result, but the test was written after both ledgers existed, so it is descriptive.
Writes results/overlap_radar.csv and results/overlap_radar.md.
"""
from __future__ import annotations

import csv
from pathlib import Path

from coverage_ledger import join_dark

HERE = Path(__file__).resolve().parent.parent
RADAR = HERE.parent / "gapwatch/ledger/ledger.csv"
DARK = 0.25
STRICT = 0.5


def main() -> None:
    radar = [dict(r, quarter=f"{r['year']}Q{r['quarter']}") for r in csv.DictReader(open(RADAR))]
    names = {r["iso3"]: r["name"] for r in radar}
    flight = [r for r in csv.DictReader(open(HERE / "results/ledger.csv")) if float(r["land_km2"]) > 0]
    joined = join_dark(radar, flight,
                       a_dark=lambda r: float(r["share_below_minimum"]),
                       b_dark=lambda r: 1 - float(r["measurable_km2"]) / float(r["land_km2"]),
                       threshold=DARK)
    rows = []
    for j in joined:
        rd, fd, f = j["a_dark"], j["b_dark"], j["b_row"]
        rows.append({
            "iso3": j["iso3"], "name": names[j["iso3"]], "quarter": j["quarter"],
            "flight_days": int(f["days"]),
            "radar_dark_share": round(rd, 3), "flight_dark_share": round(fd, 3),
            "flown_share_of_land": round(float(f["flown_km2"]) / float(f["land_km2"]), 3),
            "dark_both": j["dark_both"],
            "dark_both_strict": int(rd >= STRICT and fd >= STRICT),
        })
    with open(HERE / "results/overlap_radar.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    quarters = sorted({r["quarter"] for r in rows})
    lines = ["# Crisis countries dark to free radar and to open flight tracking", "",
             "Descriptive, not pre-registered. Method and thresholds: scripts/overlap_radar.py.", "",
             f"Quarters joined: {quarters[0]} to {quarters[-1]} ({len(quarters)}), "
             f"{len({r['iso3'] for r in rows})} crisis countries, {len(rows)} country-quarters.", ""]
    radar_dark = [r for r in rows if r["radar_dark_share"] >= DARK]
    both = [r for r in rows if r["dark_both"]]
    strict = [r for r in rows if r["dark_both_strict"]]
    lines += [f"Radar dark (25% or more below the minimum): {len(radar_dark)} country-quarters.",
              f"Of those, also dark to flight tracking: {len(both)}.",
              f"For scale, flight tracking alone was dark in "
              f"{sum(1 for r in rows if r['flight_dark_share'] >= DARK)} of all {len(rows)} "
              "crisis country-quarters, so overlap with radar is expected; the finding is which "
              "countries and quarters, not that the two coincide.",
              f"Dark to both at the stricter 50% reading: {len(strict)}.", ""]
    lines += ["## Dark to both, by country", "",
              "| Country | Quarters dark to both | Radar dark share (range) | Flight dark share (range) |",
              "|---|---|---|---|"]
    by = {}
    for r in both:
        by.setdefault(r["iso3"], []).append(r)
    for iso, rs in sorted(by.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        qs = [r["quarter"] for r in rs]
        span = qs[0] if len(qs) == 1 else f"{qs[0]} to {qs[-1]} ({len(qs)})"
        rr = [r["radar_dark_share"] for r in rs]
        fr = [r["flight_dark_share"] for r in rs]
        lines.append(f"| {names[iso]} | {span} | {min(rr):.2f} to {max(rr):.2f} | "
                     f"{min(fr):.2f} to {max(fr):.2f} |")
    lines += ["", "## Radar dark but judged by flight tracking", ""]
    seen = [r for r in radar_dark if not r["dark_both"]]
    if seen:
        for r in seen:
            lines.append(f"- {r['name']} {r['quarter']}: radar {r['radar_dark_share']:.2f}, "
                         f"flight {r['flight_dark_share']:.2f}")
    else:
        lines.append("None: every radar-dark country-quarter was also dark to flight tracking.")
    lines += ["", "## Reading this", "",
              "Dark to flight tracking mostly means nothing measurable was heard there, which in "
              "these countries is chiefly a lack of volunteer receivers, and partly that few "
              "aircraft fly there at all. It can also be interference strong enough to remove "
              "positions (see FINDINGS.md, Limits). Dark to radar means Europe's free Sentinel-1 "
              "satellites looked fewer than three times in the quarter. The two are independent "
              "systems, so a country dark to both had neither free view in that quarter. Other "
              "views existed: commercial satellites, NISAR from late 2025, optical Sentinel-2 on "
              "clear days, and paid flight-tracking feeds. This says only what was free and open.",
              ""]
    (HERE / "results/overlap_radar.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
