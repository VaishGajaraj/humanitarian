"""Sum the EU Joint Research Centre's GHSL population grid (GHS-POP R2023A, WGS84,
30 arc-seconds, CC BY 4.0) into 0.25 degree squares, so `gapwatch exposure` can count
everyone, rural people included and in every country, where free radar was dark.

    python scripts/ghsl_cells.py local/ghsl 2022,2023,2024,2025

Reads GHS_POP_E2020.zip and GHS_POP_E2025.zip from the given folder (download them from
jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/, folders
GHS_POP_E<year>_GLOBE_R2023A_4326_30ss/V1-0/). GHSL publishes epochs five years apart, its
population rescaled to the UN World Population Prospects 2022 country totals (the 2025 epoch
is a projection from those). A year between two epochs gets each square's population
interpolated in a straight line between them; that step is ours, not GHSL's. Each square is
placed at its population-weighted centre (use `gapwatch exposure --at point`), so a coastal
square is judged where its people live.

Writes quarters.csv (one row per populated square per quarter: date, centre, people) and
totals.json. Writes only inside a folder named local; nothing here is for git."""
import csv
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import rasterio

CELL = 0.25
EPOCHS = (2020, 2025)
MID = ("02-15", "05-15", "08-15", "11-15")


def squares(path: Path) -> tuple[dict, dict]:
    """People per 0.25 degree square, and people times longitude and latitude per square.
    Pixels go to the square that holds their centre, so the grid need not start on a
    square's edge. GHSL's 30 arc-second grid is one pixel wider than the globe, so its
    first and last columns overhang 180 degrees; their centres are wrapped back onto
    the globe rather than given squares beyond it."""
    inner = next(n for n in zipfile.ZipFile(path).namelist() if n.endswith(".tif"))
    with rasterio.open(f"/vsizip/{path}/{inner}") as data:
        t = data.transform
        lons = t.c + (np.arange(data.width) + 0.5) * t.a
        lons = (lons + 180.0) % 360.0 - 180.0
        cols = np.floor(lons / CELL).astype(int)
        starts = np.r_[0, np.flatnonzero(np.diff(cols)) + 1]
        lats_all = t.f + (np.arange(data.height) + 0.5) * t.e
        rows_y = np.floor(lats_all / CELL).astype(int)
        people, mx, my = {}, {}, {}
        for y in np.unique(rows_y)[::-1]:
            rows = np.flatnonzero(rows_y == y)
            block = data.read(1, window=((rows[0], rows[-1] + 1), (0, data.width))).astype(np.float64)
            block[(block < 0) | ~np.isfinite(block)] = 0
            if data.nodata is not None:
                block[block == data.nodata] = 0
            if not block.any():
                continue
            lats = lats_all[rows]
            col_sum = block.sum(axis=0)
            sums = np.add.reduceat(col_sum, starts)
            lon_m = np.add.reduceat(col_sum * lons, starts)
            lat_m = np.add.reduceat((block * lats[:, None]).sum(axis=0), starts)
            for i in np.flatnonzero(sums > 0):
                key = (int(cols[starts[i]]), int(y))
                people[key] = people.get(key, 0.0) + float(sums[i])
                mx[key] = mx.get(key, 0.0) + float(lon_m[i])
                my[key] = my.get(key, 0.0) + float(lat_m[i])
        return people, {k: (mx[k], my[k]) for k in people}


def main() -> None:
    folder, years = Path(sys.argv[1]), [int(y) for y in sys.argv[2].split(",")]
    if "local" not in folder.resolve().parts:
        raise SystemExit("the folder must sit in a folder named local")
    if any(not EPOCHS[0] <= y <= EPOCHS[1] for y in years):
        raise SystemExit(f"years must lie between the epochs {EPOCHS[0]} and {EPOCHS[1]}")
    early, early_m = squares(folder / f"GHS_POP_E{EPOCHS[0]}.zip")
    late, late_m = squares(folder / f"GHS_POP_E{EPOCHS[1]}.zip")
    keys = sorted(set(early) | set(late))
    totals = {}
    with open(folder / "quarters.csv", "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["date", "latitude", "longitude", "weight"])
        for key in keys:
            a, b = early.get(key, 0.0), late.get(key, 0.0)
            # weighted centre from both epochs together, so a square keeps one position
            ax, ay = early_m.get(key, (0.0, 0.0))
            bx, by = late_m.get(key, (0.0, 0.0))
            lon, lat = (ax + bx) / (a + b), (ay + by) / (a + b)
            for year in years:
                f = (year - EPOCHS[0]) / (EPOCHS[1] - EPOCHS[0])
                people = a + (b - a) * f
                totals[year] = totals.get(year, 0.0) + people
                if people >= 0.5:
                    for day in MID:
                        writer.writerow([f"{year}-{day}", f"{lat:.3f}", f"{lon:.3f}", f"{people:.0f}"])
    summary = {"squares": len(keys), "people_by_year": {y: round(v) for y, v in totals.items()},
               "epochs": {str(EPOCHS[0]): round(sum(early.values())), str(EPOCHS[1]): round(sum(late.values()))}}
    (folder / "totals.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
