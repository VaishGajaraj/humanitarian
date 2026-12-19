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

The measured channels are built by measure.py from partners.csv, which comes from the
complete activity file (extract_complete.py) and carries the managing agency.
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


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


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

    if new_release:
        prov["sha256"] = digest
        prov_path.write_text(json.dumps(prov, indent=1) + "\n", encoding="utf-8")
    print(f"ledger.csv: {len(keys)} rows, FY{years[0]}-FY{years[-1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
