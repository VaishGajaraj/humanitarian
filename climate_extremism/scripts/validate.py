"""Validation pass: refetch a sample of the inputs from the real sources and check the
committed results against them.

Run from climate_extremism/ with the package installed:

    python scripts/validate.py [--quick]

Checks, each printed as PASS or FAIL with numbers:

1. Georeferencing. For one PERSIANN, one CMORPH and one CHIRPS file, the value the
   reader puts in a cell is compared with the value found by looking the cell's
   centre up in the file's own latitude and longitude variables (an independent path).
2. Refetch. Sample years of PERSIANN and CMORPH (``--years``) and one year of CHIRPS
   (``--chirps-year``) are downloaded again into a fresh folder and compared with the cached monthly sums.
3. UCDP. The GED download is fetched again; its SHA-256 and row count are compared
   with the cache, and the treated-area event count is recomputed with plain csv and
   shapely (not hcommon.ucdp) and compared with results/events/area_seasons.csv.
4. Gauges. Station files for the ``--gauge-areas`` are fetched again and the station-days per
   season compared with results/area_years.csv.
5. Reproduction. The results are recomputed from the caches into a temporary copy and
   compared with the committed tables.

Nothing here writes to results/; all downloads go to a temporary folder that is
deleted at the end.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import h5py
import numpy as np

from climex import cli, gauges, rain, study
from hcommon import s3
from hcommon.gridded import CELL
from hcommon.http import fetch
from hcommon.periods import season_months

HERE = Path(__file__).resolve().parents[1]
LOCAL = HERE / "local"
RESULTS = HERE / "results"
FAILS: list[str] = []


def report(name: str, ok: bool, detail: str) -> None:
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)
    if not ok:
        FAILS.append(name)


def differ(expect, got) -> float:
    """Largest absolute difference between two values or arrays. Where only one side is
    missing (NaN) the two disagree, so that counts as an infinite difference; ``max`` and
    ``np.nanmax`` would otherwise skip it and the check would pass."""
    a, b = np.asarray(expect, dtype=float), np.asarray(got, dtype=float)
    if (np.isnan(a) != np.isnan(b)).any():
        return float("inf")
    both = ~np.isnan(a)
    return float(np.abs(a[both] - b[both]).max()) if both.any() else 0.0


def _lookup(handle, variable: str, lat_name: str, lon_name: str, lat: float, lon: float) -> float:
    """Value at the file grid point nearest (lat, lon), found from the file's own axes."""

    lats, lons = handle[lat_name][:], handle[lon_name][:]
    lon_axis = lon % 360 if lons.max() > 180 else lon
    r, c = int(np.abs(lats - lat).argmin()), int(np.abs(lons - lon_axis).argmin())
    data = handle[variable]
    if data.shape[1:] == (lats.size, lons.size):
        raw = data[0, r, c]
    elif data.shape[1:] == (lons.size, lats.size):
        raw = data[0, c, r]
    else:
        raise ValueError(f"unexpected shape {data.shape}")
    value = float(raw)
    for key in ("_FillValue", "missing_value"):
        if key in data.attrs and value in np.atleast_1d(data.attrs[key]).astype(float):
            return float("nan")
    if value < 0:
        return float("nan")
    if "scale_factor" in data.attrs:
        value *= float(np.atleast_1d(data.attrs["scale_factor"])[0])
    if "add_offset" in data.attrs:
        value += float(np.atleast_1d(data.attrs["add_offset"])[0])
    return value


def check_georef(tmp: Path) -> None:
    from hcommon.gridded import read_daily

    box = rain.STUDY_BOX
    probes = [(12, 40), (100, 150), (60, 220), (150, 270)]  # (row, col) within the box
    for product, year in (("persiann", 2016), ("cmorph", 2016)):
        spec = rain.PRODUCTS[product]
        days = rain.day_keys(product, year)
        day = sorted(days)[200]
        path = tmp / f"{product}.nc"
        path.write_bytes(fetch(s3.object_url(spec["bucket"], days[day]["key"]), timeout=180, retries=4))
        grid = read_daily(str(path), spec["variable"], box)
        worst, checked = 0.0, 0
        with h5py.File(path, "r") as handle:
            for r, c in probes:
                lat = (box.j0 + r + 0.5) * CELL
                lon = (box.i0 + c + 0.5) * CELL
                expect = _lookup(handle, spec["variable"], "lat", "lon", lat, lon)
                got = float(grid[r, c])
                if np.isnan(expect) and np.isnan(got):
                    continue
                worst = max(worst, differ(expect, got))
                checked += 1
        report(f"georef {product} {day}", worst < 1e-3 and checked > 0,
               f"{checked} cells looked up by the file's own lat/lon, largest difference {worst:.4g} mm")


def check_refetch(tmp: Path, years: list[int], chirps_year: int | None) -> None:
    for year in years:
        for product in rain.PRODUCTS:
            rain.year_months(product, year, tmp / "rain")
            with np.load(tmp / "rain" / product / f"{year}.npz") as new, \
                    np.load(LOCAL / "rain" / product / f"{year}.npz") as old:
                files = int(new["files"])
                same_files = files == int(old["files"])
                diff = differ(old["sums"], new["sums"])
                valid_same = bool((new["valid"] == old["valid"]).all())
            report(f"refetch {product} {year}", same_files and valid_same and diff < 1e-3,
                   f"files {files}, valid days identical {valid_same}, largest sum difference {diff:.3g} mm")
    if chirps_year is not None:
        rain.chirps_year(chirps_year, tmp / "rain")
        with np.load(tmp / "rain" / "chirps" / f"{chirps_year}.npz") as new, \
                np.load(LOCAL / "rain" / "chirps" / f"{chirps_year}.npz") as old:
            a, b = new["sums"], old["sums"]
            nan_same = bool((np.isnan(a) == np.isnan(b)).all())
            diff = float(np.nanmax(np.abs(a - b)))
        report(f"refetch chirps {chirps_year}", nan_same and diff < 1e-3,
               f"missing cells identical {nan_same}, largest difference {diff:.3g} mm")
        # Independent georeferencing check on CHIRPS: mean of the 25 fine cells found by
        # the file's own latitude/longitude, for a few 0.25 degree cells.
        url = rain.CHIRPS["url"].format(year=chirps_year)
        path = tmp / "chirps.nc"
        path.write_bytes(fetch(url, timeout=900))
        box = rain.STUDY_BOX
        worst, checked = 0.0, 0
        with h5py.File(path, "r") as handle, np.load(tmp / "rain" / "chirps" / f"{chirps_year}.npz") as new:
            lats, lons = handle["latitude"][:], handle["longitude"][:]
            data = handle["precip"]
            for r, c in ((12, 40), (100, 150), (60, 220), (150, 270)):
                south, west = (box.j0 + r) * CELL, (box.i0 + c) * CELL
                rows = np.where((lats > south) & (lats < south + CELL))[0]
                cols = np.where((lons > west) & (lons < west + CELL))[0]
                block = data[6, rows.min():rows.max() + 1, cols.min():cols.max() + 1].astype(float)
                if block.size != 25 or (block < 0).any():
                    continue
                worst = max(worst, differ(block.mean(), float(new["sums"][6, r, c])))
                checked += 1
        report(f"georef chirps {chirps_year}-07", checked > 0 and worst < 1e-2,
               f"{checked} cells averaged from the file's own lat/lon, largest difference {worst:.3g} mm")


def check_ucdp(tmp: Path) -> None:
    from shapely.geometry import Point
    from shapely.prepared import prep

    url = cli.ucdp_url()
    body = fetch(url, timeout=900)
    cached = sorted((LOCAL / "ucdp").glob("*.zip"))
    same = bool(cached) and hashlib.sha256(body).hexdigest() == hashlib.sha256(cached[0].read_bytes()).hexdigest()
    report("UCDP download matches cache", same, f"{len(body)} bytes, SHA-256 identical {same}")
    with zipfile.ZipFile(io.BytesIO(body)) as zf:
        name = [n for n in zf.namelist() if n.endswith(".csv")][0]
        rows = list(csv.DictReader(io.TextIOWrapper(zf.open(name), encoding="utf-8")))
    report("UCDP rows", len(rows) == 417968, f"{len(rows)} rows (provenance says 417968)")

    shapes = cli.outlines()
    committed = {}
    with open(RESULTS / "events" / "area_seasons.csv") as fh:
        for row in csv.DictReader(fh):
            committed[(row["area"], int(row["season_year"]))] = int(row["events"])
    for pair in study.PAIRS:
        area = study.AREAS[pair.treated]
        outline = prep(shapes[pair.treated])
        lookup = {ym: y for y in study.season_years(area) for ym in season_months(y, area.season)}
        counts: dict[int, int] = {}
        for row in rows:
            if row["where_prec"] not in ("1", "2", "3", "4"):
                continue
            point = Point(float(row["longitude"]), float(row["latitude"]))
            if not outline.contains(point):
                continue
            season_year = lookup.get((int(row["date_start"][:4]), int(row["date_start"][5:7])))
            if season_year is None:
                continue
            counts[season_year] = counts.get(season_year, 0) + 1
        theirs = {y: committed[(a, y)] for (a, y) in committed if a == pair.treated}
        mine = {y: counts.get(y, 0) for y in theirs}
        report(f"UCDP recount {pair.treated}", mine == theirs,
               f"{sum(theirs.values())} events committed, {sum(mine.values())} recounted in the same seasons")


def check_gauges(tmp: Path, area_key: str) -> None:
    cache = tmp / "ghcn"
    stations, spans = gauges.load_metadata(cache)
    inside = gauges.stations_in_areas(stations, spans, cli.outlines(), study.FIRST_YEAR)[area_key]
    per_station = {s: gauges.station_counts(s, cache, study.FIRST_YEAR - 1, study.LAST_YEAR) for s in inside}
    area = study.AREAS[area_key]
    committed = {}
    with open(RESULTS / "area_years.csv") as fh:
        for row in csv.DictReader(fh):
            if row["area"] == area_key:
                committed[int(row["season_year"])] = int(row["station_days"])
    mine = {y: sum(sum(c.get(m, 0) for m in season_months(y, area.season)) for c in per_station.values())
            for y in committed}
    report(f"gauges refetch {area_key}", mine == committed,
           f"{len(inside)} stations, {sum(committed.values())} station-days committed, {sum(mine.values())} refetched")


def check_reproduction(tmp: Path) -> None:
    copy = tmp / "repro"
    shutil.copytree(RESULTS, copy)
    old_results = cli.RESULTS
    cli.RESULTS = copy
    try:
        cli.main(["run"])
        cli.main(["events"])
    finally:
        cli.RESULTS = old_results
    for name in ("area_years.csv", "tests.json", "events/area_seasons.csv", "events/tests.json"):
        same = (copy / name).read_bytes() == (RESULTS / name).read_bytes()
        report(f"reproduce {name}", same, "identical to the committed file" if same else "differs")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="skip the large refetches")
    parser.add_argument("--only-refetch", action="store_true", help="run only the large refetches")
    parser.add_argument("--years", type=int, nargs="+", default=[2005, 2019],
                        help="PERSIANN and CMORPH years to refetch (default 2005 2019)")
    parser.add_argument("--chirps-year", type=int, default=2012, help="CHIRPS year to refetch (default 2012)")
    parser.add_argument("--gauge-areas", nargs="+", default=["mali_north_centre"],
                        help="areas whose gauge files are refetched (default mali_north_centre)")
    args = parser.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix="climex-validate-", dir=LOCAL))
    try:
        if not args.only_refetch:
            check_georef(tmp)
            check_ucdp(tmp)
            for key in args.gauge_areas:
                check_gauges(tmp, key)
            check_reproduction(tmp)
        if not args.quick:
            check_refetch(tmp, args.years, args.chirps_year)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{len(FAILS)} check(s) failed" + (": " + ", ".join(FAILS) if FAILS else ""))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
