"""Build the US foreign-aid ledger and the measured aid channels from ForeignAssistance.gov.

    python aid_rebuild/fa_ledger/build.py RAW_USG_SECTOR_CSV

RAW_USG_SECTOR_CSV is ForeignAssistance.gov's "USG sector summary" download
(us_foreign_aid_usg_sector.csv): obligations and disbursements by country, US
category and fiscal year. It is 20 MB and is not committed; `provenance.json` records
where it came from and its SHA-256, and this script refuses a file with another hash
unless --new-release is given (then provenance.json is rewritten).

Writes, next to this file:
- ledger.csv: country x US category x fiscal year (FY2019 on), obligations and
  disbursements in constant dollars as the file gives them, for every country.
- measured_channels.csv: for the countries in countries.json, one row per country and
  US category with a baseline (mean FY2023-FY2024 obligations), FY2025 obligations, the
  FY2026 partial year, disbursements, and a status by the rule below.

Status rule (new obligations only; money already obligated can keep flowing):
  FY2025 obligations >= 75% of baseline   -> operating
  10% to 75%                              -> reduced
  under 10%, or net deobligation          -> terminated
Rows with a baseline under $1M are left out: too small to call a channel.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIRST_YEAR = 2019
CATEGORY_SLUG = {
    "Peace and Security": "peace_security",
    "Democracy, Human Rights, and Governance": "democracy_governance",
    "Health": "health",
    "Education and Social Services": "education_social",
    "Economic Development": "economic_development",
    "Environment": "environment",
    "Humanitarian Assistance": "humanitarian",
    "Program Support": "program_support",
    "Multi-sector": "multi_sector",
}
TYPES = {"Obligations": "obligations", "Disbursements": "disbursements"}
MIN_BASELINE = 1_000_000


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def status(base: float, now: float) -> str:
    ratio = now / base
    return "operating" if ratio >= 0.75 else "reduced" if ratio >= 0.10 else "terminated"


def main(argv: list[str]) -> int:
    new_release = "--new-release" in argv
    args = [a for a in argv if a != "--new-release"]
    if len(args) != 1:
        print(__doc__)
        return 2
    raw = Path(args[0])
    prov_path = HERE / "provenance.json"
    prov = json.loads(prov_path.read_text(encoding="utf-8"))
    digest = sha256(raw)
    if digest != prov["sha256"] and not new_release:
        print(f"refused: {raw} has SHA-256 {digest}, provenance.json expects {prov['sha256']}; pass --new-release for a new download")
        return 1

    cells: dict[tuple, float] = defaultdict(float)
    names: dict[str, str] = {}
    with raw.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            kind = TYPES.get(r["Transaction Type Name"])
            year = int(r["Fiscal Year"])
            if kind is None or year < FIRST_YEAR:
                continue
            cat = CATEGORY_SLUG[r["US Category Name"]]
            names[r["Country Code"]] = r["Country Name"]
            cells[(r["Country Code"], cat, year, kind)] += float(r["constant_amount"] or 0)

    years = sorted({k[2] for k in cells})
    keys = sorted({(c, cat, y) for c, cat, y, _ in cells})
    with (HERE / "ledger.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["country_code", "country_name", "us_category", "fiscal_year", "obligations", "disbursements"])
        for c, cat, y in keys:
            w.writerow([c, names[c], cat, y, round(cells.get((c, cat, y, "obligations"), 0.0)),
                        round(cells.get((c, cat, y, "disbursements"), 0.0))])

    regions = json.loads((HERE / "countries.json").read_text(encoding="utf-8"))["regions"]
    rows = []
    for region, codes in regions.items():
        for c in codes:
            for cat in CATEGORY_SLUG.values():
                ob = {y: cells.get((c, cat, y, "obligations"), 0.0) for y in years}
                db = {y: cells.get((c, cat, y, "disbursements"), 0.0) for y in years}
                base = (ob.get(2023, 0.0) + ob.get(2024, 0.0)) / 2
                if base < MIN_BASELINE:
                    continue
                rows.append({"country_code": c, "country_name": names.get(c, c), "region": region, "us_category": cat,
                             "obl_base": round(base), "obl_2025": round(ob.get(2025, 0.0)),
                             "obl_2026_to_date": round(ob.get(2026, 0.0)),
                             "disb_2024": round(db.get(2024, 0.0)), "disb_2025": round(db.get(2025, 0.0)),
                             "change_pct": round(100 * (ob.get(2025, 0.0) - base) / base, 1),
                             "status": status(base, ob.get(2025, 0.0))})
    with (HERE / "measured_channels.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    if new_release:
        prov["sha256"] = digest
        prov_path.write_text(json.dumps(prov, indent=1) + "\n", encoding="utf-8")
    print(f"ledger.csv: {len(keys)} rows, FY{years[0]}-FY{years[-1]}; measured_channels.csv: {len(rows)} rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
