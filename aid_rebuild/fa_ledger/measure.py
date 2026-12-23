"""Turn partners.csv into measured aid channels for the countries in countries.json.

    python aid_rebuild/fa_ledger/measure.py

Writes two tables:
- obligations.csv: new obligations by country and US category for FY2023, FY2024, their mean,
  FY2025 and FY2026 to date, from every US agency except the Millennium Challenge Corporation
  (MCC). Nothing is left out for being small. Every total quoted anywhere comes from here.
- measured_channels.csv: one channel per country and US category, plus one per country for
  MCC, each with a status. Small channels are left out (see below), so never add this table up.

Why MCC is apart: MCC obligates a whole multi-year compact in the year it is signed or
enters into force (in partners.csv, Indonesia's $644M in FY2024 and Nepal's $484M in
FY2023), then spends it over five years. Against a FY2023-FY2024 baseline that makes a
continuing compact look like a cut. So MCC channels are measured on disbursements.

Status rule. For ordinary channels, FY2025 obligations against the mean of FY2023 and
FY2024; for MCC channels, FY2025 disbursements against the mean of FY2023 and FY2024
disbursements (when that mean is zero, any FY2025 spending is operating, none is paused,
and change_pct is left empty):
  >= 75%                        -> operating
  10% to 75%                    -> reduced
  under 10%, or a net reversal  -> terminated
Channels whose FY2023-FY2024 mean obligations (or, for MCC, mean obligations or mean
disbursements) are under $1M are left out, so programs that start in FY2026 have no
channel yet (Fiji's MCC program, $11.7M obligated in FY2026, is one).
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIN_BASELINE = 1_000_000
YEARS = (2023, 2024, 2025, 2026)
SLUG = {"Peace and Security": "peace_security", "Democracy, Human Rights, and Governance": "democracy_governance",
        "Health": "health", "Education and Social Services": "education_social",
        "Economic Development": "economic_development", "Environment": "environment",
        "Humanitarian Assistance": "humanitarian", "Program Support": "program_support", "Multi-sector": "multi_sector"}


def status(base: float, now: float) -> str:
    if base <= 0:
        # Nothing spent in the baseline years (a compact just signed): spending now means it
        # is running; no spending yet is "paused", never "terminated", because nothing ended.
        return "operating" if now > 0 else "paused"
    ratio = now / base
    return "operating" if ratio >= 0.75 else "reduced" if ratio >= 0.10 else "terminated"


def main() -> int:
    regions = json.loads((HERE / "countries.json").read_text(encoding="utf-8"))["regions"]
    order = [(c, r) for r, codes in regions.items() for c in codes]
    obl: dict[tuple, float] = defaultdict(float)
    dis: dict[tuple, float] = defaultdict(float)
    names: dict[str, str] = {}
    mcc_cat: dict[str, dict] = defaultdict(lambda: defaultdict(float))
    with (HERE / "partners.csv").open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            c, y = r["country_code"], int(r["fiscal_year"])
            names[c] = r["country_name"]
            key = (c, "mcc" if r["managing_agency"] == "MCC" else SLUG[r["us_category"]], y)
            obl[key] += float(r["obligations"])
            dis[key] += float(r["disbursements"])
            if r["managing_agency"] == "MCC":
                mcc_cat[c][SLUG[r["us_category"]]] += float(r["obligations"])
    with (HERE / "obligations.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["country_code", "country_name", "region", "us_category", "obl_2023", "obl_2024", "obl_base", "obl_2025",
                    "obl_2026_to_date"])
        for c, region in order:
            for cat in SLUG.values():
                y23, y24, y25, y26 = (obl.get((c, cat, y), 0.0) for y in YEARS)
                if any((y23, y24, y25, y26)):
                    w.writerow([c, names[c], region, cat, *(round(v) for v in (y23, y24, (y23 + y24) / 2, y25, y26))])
    rows = []
    for c, region in order:
        for cat in [*SLUG.values(), "mcc"]:
            g = lambda d, y: d.get((c, cat, y), 0.0)  # noqa: E731
            mcc = cat == "mcc"
            base_o = (g(obl, 2023) + g(obl, 2024)) / 2
            base_d = (g(dis, 2023) + g(dis, 2024)) / 2
            if max(base_o, base_d if mcc else 0.0) < MIN_BASELINE:
                continue
            base, now = (base_d, g(dis, 2025)) if mcc else (base_o, g(obl, 2025))
            sector = max(mcc_cat[c], key=mcc_cat[c].get) if mcc else cat
            rows.append({"country_code": c, "country_name": names[c], "region": region, "us_category": sector,
                         "agency": "MCC" if mcc else "all but MCC", "basis": "disbursements" if mcc else "obligations",
                         "obl_base": round(base_o), "obl_2025": round(g(obl, 2025)), "obl_2026_to_date": round(g(obl, 2026)),
                         "disb_2024": round(g(dis, 2024)), "disb_2025": round(g(dis, 2025)),
                         "change_pct": round(100 * (now - base) / base, 1) if base > 0 else "",
                         "status": status(base, now)})
    with (HERE / "measured_channels.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"measured_channels.csv: {len(rows)} rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
