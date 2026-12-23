"""Stream ForeignAssistance.gov's complete activity file into two small, committable tables.

    curl -s URL | python aid_rebuild/fa_ledger/extract_complete.py -          # or a local path

The complete file (us_foreign_aid_complete.csv, about 3.7 GB) is never stored in the
repository. One pass writes, next to this file:

- crosswalk.csv: for every country, FY2022-FY2025 obligations by US category and sector
  against the DAC (OECD) sector and purpose code the same activities carry. It is the
  dated crosswalk from the US taxonomy to the international one, weighted by money.
- partners.csv: for the countries in countries.json, FY2022 onward, obligations and
  disbursements by country, fiscal year, US category, managing agency and implementing
  partner category and sub-category. Partner **names** are not kept: the categories
  (government, NGO, multilateral, enterprise ...) are what a rebuild needs, and names can
  identify people.
- activities.csv: for the same countries and years, how many distinct activities had a
  positive obligation or disbursement, by country, fiscal year, managing agency, US
  category and partner category. An activity that spans two categories is in two of those
  rows, so they must not be added up. Two kinds of total row count each activity once: one
  per managing agency (category and partner "ALL") and one per country (agency "ALL" too).
  Activity names and ids are not kept.
- large_items.csv: for the same countries and years, every single obligation record of
  $100M or more, by the account that paid for it. One record this size can move a whole
  country's total, so a reader should be able to see it.
- complete_provenance.json: row counts and the SHA-256 of the bytes read.

Amounts are the "Constant Dollar Amount" column.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TYPES = {"Obligations": "obligations", "Disbursements": "disbursements"}
LARGE = 100_000_000


class Hashing(io.RawIOBase):
    def __init__(self, raw) -> None:
        self.raw, self.h, self.n = raw, hashlib.sha256(), 0

    def readable(self) -> bool:
        return True

    def readinto(self, b) -> int:
        data = self.raw.read(len(b))
        self.h.update(data)
        self.n += len(data)
        b[:len(data)] = data
        return len(data)


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    raw = sys.stdin.buffer if argv[0] == "-" else open(argv[0], "rb")
    hashed = Hashing(raw)
    text = io.TextIOWrapper(io.BufferedReader(hashed, 1 << 20), encoding="utf-8", newline="")
    regions = json.loads((HERE / "countries.json").read_text(encoding="utf-8"))["regions"]
    tracked = {c: r for r, codes in regions.items() for c in codes}

    cross: dict[tuple, float] = defaultdict(float)
    parts: dict[tuple, float] = defaultdict(float)
    acts: dict[tuple, set] = defaultdict(set)
    large: list[tuple] = []
    rows = kept = bad_year = 0
    for r in csv.DictReader(text):
        rows += 1
        kind = TYPES.get(r["Transaction Type Name"])
        try:
            year = int(r["Fiscal Year"])
        except ValueError:
            bad_year += 1
            continue
        if kind is None or year < 2022:
            continue
        amount = float(r["Constant Dollar Amount"] or 0)
        if kind == "obligations" and year <= 2025:
            cross[(r["US Category Name"], r["US Sector Name"], r["International Sector Code"],
                   r["International Sector Name"], r["International Purpose Code"], r["International Purpose Name"])] += amount
        code = r["Country Code"]
        if code in tracked:
            kept += 1
            parts[(code, r["Country Name"], tracked[code], year, r["US Category Name"], r["Managing Agency Acronym"],
                   r["Implementing Partner Category Name"], r["Implementing Partner Sub-category Name"], kind)] += amount
            if kind == "obligations" and abs(amount) >= LARGE:
                large.append((code, r["Country Name"], year, r["Managing Agency Acronym"], r["US Category Name"],
                              r["Funding Account Name"], round(amount)))
            if amount > 0:
                aid = r["Activity ID"]
                acts[(code, year, r["Managing Agency Acronym"], r["US Category Name"], r["Implementing Partner Category Name"], kind)].add(aid)
                acts[(code, year, r["Managing Agency Acronym"], "ALL", "ALL", kind)].add(aid)
                acts[(code, year, "ALL", "ALL", "ALL", kind)].add(aid)

    with (HERE / "crosswalk.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["us_category", "us_sector", "dac_sector_code", "dac_sector", "dac_purpose_code", "dac_purpose",
                    "obligations_fy2022_2025"])
        for k, v in sorted(cross.items()):
            if round(v):
                w.writerow([*k, round(v)])
    merged: dict[tuple, dict] = defaultdict(lambda: {"obligations": 0.0, "disbursements": 0.0})
    for (*key, kind), v in parts.items():
        merged[tuple(key)][kind] += v
    with (HERE / "partners.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["country_code", "country_name", "region", "fiscal_year", "us_category", "managing_agency",
                    "partner_category", "partner_subcategory", "obligations", "disbursements"])
        for k, v in sorted(merged.items()):
            if round(v["obligations"]) or round(v["disbursements"]):
                w.writerow([*k, round(v["obligations"]), round(v["disbursements"])])
    with (HERE / "activities.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["country_code", "fiscal_year", "managing_agency", "us_category", "partner_category", "transaction",
                    "activities"])
        for k, v in sorted(acts.items()):
            w.writerow([*k, len(v)])
    with (HERE / "large_items.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["country_code", "country_name", "fiscal_year", "managing_agency", "us_category", "funding_account", "obligations"])
        w.writerows(sorted(large, key=lambda r: (r[0], r[2], -r[-1])))
    prov = {"file": "us_foreign_aid_complete.csv", "rows_read": rows, "rows_kept_for_partners": kept,
            "rows_without_a_fiscal_year": bad_year,
            "bytes": hashed.n, "sha256": hashed.h.hexdigest()}
    (HERE / "complete_provenance.json").write_text(json.dumps(prov, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(prov))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
