"""Sum Meta and CIESIN's High Resolution Settlement Layer (HRSL, CC BY 4.0, about 30 m)
into 0.25 degree squares, so `gapwatch exposure` can count people, rural people
included, where free radar was dark.

    python scripts/population_cells.py local/pop 2021,2022,2023

Downloads each of the map's tiles from its open AWS bucket into the given folder, adds
it up square by square and deletes it, then writes one row per populated square per
quarter (the square's centre and its population) to quarters.csv. Resumes where it
stopped. Writes only inside a folder named local; nothing here is for git."""
import csv
import json
import math
import re
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window

BASE = "https://dataforgood-fb-data.s3.amazonaws.com/hrsl-cogs/hrsl_general/"
CELL = 0.25

folder, years = Path(sys.argv[1]), [int(y) for y in sys.argv[2].split(",")]
if "local" not in folder.resolve().parts:
    raise SystemExit("the folder must sit in a folder named local")
folder.mkdir(parents=True, exist_ok=True)
state_file = folder / "sums.json"
state = json.loads(state_file.read_text()) if state_file.exists() else {"done": [], "sums": {}}
sums = defaultdict(float, {tuple(map(int, k.split(","))): v for k, v in state["sums"].items()})

vrt = urllib.request.urlopen(BASE + "hrsl_general-latest.vrt").read().decode()
tiles = re.findall(r"<SourceFilename[^>]*>([^<]+)</SourceFilename>", vrt)


def add_tile(path: Path) -> float:
    total = 0.0
    with rasterio.open(path) as data:
        left, top = data.transform.c, data.transform.f
        dx, dy = data.transform.a, data.transform.e
        cols = np.floor((left + (np.arange(data.width) + 0.5) * dx) / CELL).astype(int)
        starts = np.r_[0, np.flatnonzero(np.diff(cols)) + 1]
        step = 1024
        for row in range(0, data.height, step):
            rows = min(step, data.height - row)
            block = data.read(1, window=Window(0, row, data.width, rows))
            block = np.where(np.isfinite(block) & (block > 0), block, 0.0)
            lats = np.floor((top + (np.arange(row, row + rows) + 0.5) * dy) / CELL).astype(int)
            for lat_index in np.unique(lats):
                part = block[lats == lat_index].sum(axis=0)
                by_col = np.add.reduceat(part, starts)
                for start, value in zip(starts, by_col):
                    if value > 0:
                        sums[(int(cols[start]), int(lat_index))] += float(value)
                        total += float(value)
    return total


for number, tile in enumerate(tiles, 1):
    if tile in state["done"]:
        continue
    local_tile = folder / "tile.tif"
    urllib.request.urlretrieve(BASE + tile, local_tile)
    total = add_tile(local_tile)
    local_tile.unlink()
    state["done"].append(tile)
    state["sums"] = {f"{x},{y}": v for (x, y), v in sums.items()}
    state_file.write_text(json.dumps(state))
    print(f"{number}/{len(tiles)} tiles, {total / 1e6:.1f}M people in this one, {sum(sums.values()) / 1e9:.2f}B so far", flush=True)

mid = ("02-15", "05-15", "08-15", "11-15")
with open(folder / "quarters.csv", "w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["date", "latitude", "longitude", "weight"])
    for (x, y), people in sorted(sums.items()):
        for year in years:
            for day in mid:
                writer.writerow([f"{year}-{day}", f"{(y + 0.5) * CELL:.3f}", f"{(x + 0.5) * CELL:.3f}", f"{people:.0f}"])
print(f"{len(sums)} squares, {sum(sums.values()) / 1e9:.2f} billion people")
