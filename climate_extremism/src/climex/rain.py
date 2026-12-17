"""Daily rainfall from NOAA's two 0.25 degree climate data records, summed by month.

Both products are read straight from their public AWS buckets, one day at a time;
each day's file is read for the study box and deleted. What is kept, in the local
folder only, is per product and year: the monthly sum (mm) and the number of days with
a value, for every cell in the box.
"""

from __future__ import annotations

import calendar
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from hcommon import s3
from hcommon.gridded import Box, read_daily
from hcommon.http import fetch

# lon -20 to 55 E, lat -5 to 40 N on the global 0.25 degree grid.
STUDY_BOX = Box(i0=-80, i1=220, j0=-20, j1=160)

PRODUCTS = {
    "persiann": {"bucket": "noaa-cdr-precip-persiann-pds", "variable": "precipitation",
                 "prefix": "data/{year}/", "pattern": re.compile(r"_(\d{8})_c\d+\.nc$"),
                 "name": "PERSIANN-CDR v01r01, NOAA Climate Data Record",
                 "licence": "NOAA open data (public domain in the US)"},
    "cmorph": {"bucket": "noaa-cdr-precip-cmorph-pds", "variable": "cmorph",
               "prefix": "data/daily/0.25deg/{year}/", "pattern": re.compile(r"_(\d{8})\.nc$"),
               "name": "CMORPH-CDR V1.0 daily 0.25 degree, NOAA Climate Data Record",
               "licence": "NOAA open data (public domain in the US)"},
}


def day_keys(product: str, year: int, *, lister=s3.list_objects) -> dict[str, dict]:
    """Map of YYYYMMDD to the object (key, size) for one product and year. Where a day
    has more than one file (a reprocessing), the last key in sort order wins."""

    spec = PRODUCTS[product]
    objects, _ = lister(spec["bucket"], spec["prefix"].format(year=year))
    days = {}
    for obj in sorted(objects, key=lambda o: o["key"]):
        match = spec["pattern"].search(obj["key"])
        if match and match.group(1).startswith(str(year)):
            days[match.group(1)] = obj
    return days


def _read_one(product: str, obj: dict, box: Box, fetcher):
    spec = PRODUCTS[product]
    with tempfile.NamedTemporaryFile(suffix=".nc") as handle:
        handle.write(fetcher(s3.object_url(spec["bucket"], obj["key"]), timeout=180, retries=4))
        handle.flush()
        return read_daily(handle.name, spec["variable"], box)


def year_months(product: str, year: int, out: Path, *, box: Box = STUDY_BOX, workers: int = 16,
                fetcher=fetch, lister=s3.list_objects) -> dict:
    """Monthly sums and valid-day counts for one product and year, saved as
    ``out/<product>/<year>.npz``. Returns a small record for provenance."""

    import numpy as np

    target = out / product / f"{year}.npz"
    if target.exists():
        with np.load(target) as saved:
            return {"product": product, "year": year, "files": int(saved["files"]), "bytes": int(saved["bytes"]),
                    "cached": True}
    days = day_keys(product, year, lister=lister)
    sums = np.zeros((12,) + box.shape, dtype="float64")
    valid = np.zeros((12,) + box.shape, dtype="int16")

    def work(item):
        day, obj = item
        return int(day[4:6]) - 1, _read_one(product, obj, box, fetcher)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for month, values in pool.map(work, sorted(days.items())):
            ok = ~np.isnan(values)
            sums[month][ok] += values[ok]
            valid[month] += ok
    expected = 366 if calendar.isleap(year) else 365
    target.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(target, sums=sums.astype("float32"), valid=valid, files=len(days),
                        bytes=sum(o["size"] for o in days.values()), box=np.array([box.i0, box.i1, box.j0, box.j1]))
    return {"product": product, "year": year, "files": len(days), "days_in_year": expected,
            "bytes": sum(o["size"] for o in days.values()), "cached": False}


def load_months(product: str, years: list[int], out: Path):
    """Arrays sums[year, month, j, i] and valid[...] for the years asked."""

    import numpy as np

    sums, valid = [], []
    for year in years:
        with np.load(out / product / f"{year}.npz") as saved:
            sums.append(saved["sums"])
            valid.append(saved["valid"])
    return np.stack(sums), np.stack(valid)


CHIRPS = {
    "name": "CHIRPS v3.0 monthly, Climate Hazards Center, UC Santa Barbara",
    "url": "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/global/netcdf/by_year/chirps-v3.0.{year}.monthly.nc",
    "licence": "CC BY 4.0 (Climate Hazards Center)",
}


def chirps_year(year: int, out: Path, box: Box = STUDY_BOX, *, fetcher=fetch) -> dict:
    """Monthly CHIRPS totals for one year, averaged to 0.25 degree cells over the study
    box, saved as out/chirps/<year>.npz (sums [12, j, i], NaN where any 0.05 degree cell
    is missing). The downloaded yearly file (about 200 MB) is deleted after reading."""

    import numpy as np

    from hcommon.gridded import read_monthly_coarsened

    target = out / "chirps" / f"{year}.npz"
    if target.exists():
        return {"product": "chirps", "year": year, "cached": True}
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".nc", dir=out) as tmp:
        body = fetcher(CHIRPS["url"].format(year=year), timeout=900)
        tmp.write(body)
        tmp.flush()
        sums = read_monthly_coarsened(tmp.name, "precip", box)
    if sums.shape[0] != 12:
        raise ValueError(f"CHIRPS {year}: {sums.shape[0]} months")
    np.savez_compressed(target, sums=sums.astype("float32"), bytes=len(body), box=np.array(
        [box.i0, box.i1, box.j0, box.j1]))
    return {"product": "chirps", "year": year, "bytes": len(body), "cached": False}
