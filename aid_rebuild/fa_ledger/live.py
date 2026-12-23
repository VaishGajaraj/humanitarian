"""List the US aid channels still receiving money in FY2026, per country.

    python aid_rebuild/fa_ledger/live.py

Reads activities.csv and writes live_channels.csv: for each tracked country, every
managing agency, US category and partner category with at least one activity that
received a disbursement in FY2026, next to the count for the same channel in FY2024.
These are the places a restart can build on: programs, partners and paperwork that
still exist. "Program Support" rows are operating costs (staff, offices, contracts that
keep a mission running), not programs, so each row says whether it is programmatic.
FY2026 is a partial year and reporting lags, so a missing row is not proof
that nothing is running; a present row is evidence that something is.

partner_subcategory comes from partners.csv: it says whose company, charity or government
the partner is. "Government" alone is ambiguous: for the Peace Corps, MCC, Treasury and the
Defense Department it means the US government itself, not the country's.
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOW, BEFORE = 2026, 2024


def main() -> int:
    regions = json.loads((HERE / "countries.json").read_text(encoding="utf-8"))["regions"]
    region_of = {c: r for r, codes in regions.items() for c in codes}
    counts: dict[tuple, dict[int, int]] = defaultdict(dict)
    with (HERE / "activities.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["transaction"] != "disbursements" or r["us_category"] == "ALL":  # a total row
                continue
            key = (r["country_code"], r["managing_agency"], r["us_category"], r["partner_category"])
            counts[key][int(r["fiscal_year"])] = int(r["activities"])
    detail: dict[tuple, set[str]] = defaultdict(set)
    with (HERE / "partners.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            # This year's payments first; if they net to nothing, the same channel in earlier
            # years; if it is new, the same agency and partner category in other countries.
            pc = r["partner_category"]
            for key, use in (((r["country_code"], r["managing_agency"], r["us_category"], pc),
                              int(r["fiscal_year"]) == NOW and float(r["disbursements"]) != 0),
                             ((r["country_code"], r["managing_agency"], r["us_category"], pc, "any year"), True),
                             ((r["managing_agency"], pc), True)):
                if use:
                    detail[key].add(r["partner_subcategory"])
    rows = [{"country_code": c, "region": region_of.get(c, ""), "managing_agency": ag, "us_category": cat,
             "partner_category": pc, "partner_subcategory": "; ".join(sorted(detail[(c, ag, cat, pc)] or detail[(c, ag, cat, pc, "any year")]
                                                                             or detail[(ag, pc)])),
             "programmatic": "no" if cat == "Program Support" else "yes",
             "activities_fy2024": v.get(BEFORE, 0), "activities_fy2026": v[NOW]}
            for (c, ag, cat, pc), v in sorted(counts.items()) if v.get(NOW, 0) > 0]
    with (HERE / "live_channels.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"live_channels.csv: {len(rows)} rows in {len({r['country_code'] for r in rows})} countries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
