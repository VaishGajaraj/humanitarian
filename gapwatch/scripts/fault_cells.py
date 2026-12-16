"""Turn the GEM Global Active Faults map into one row per 0.25 degree cell per quarter,
weighted by the kilometres of mapped active fault in the cell, so `gapwatch exposure`
can count how much of the world's earthquake country was in the radar hole.

    python scripts/fault_cells.py local/faults/gem_faults.geojson local/faults/part0.csv 2021,2022,2023 0 6

Rows give each cell's centre, never a fault trace. The last two arguments split the
cells into parts by column, for parallel runs. Writes only inside a folder named local."""
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

source, out = Path(sys.argv[1]), Path(sys.argv[2])
years = [int(y) for y in sys.argv[3].split(",")]
part, parts = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 1)
if "local" not in out.resolve().parts:
    raise SystemExit("the output must sit in a folder named local")
CELL, STEP_KM = 0.25, 1.0
km_in_cell = defaultdict(float)


def km_between(a, b):
    lat = math.radians((a[1] + b[1]) / 2)
    dx = (b[0] - a[0]) * 111.32 * math.cos(lat)
    dy = (b[1] - a[1]) * 110.57
    return math.hypot(dx, dy)


for feature in json.load(open(source))["features"]:
    geometry = feature.get("geometry") or {}
    lines = [geometry["coordinates"]] if geometry.get("type") == "LineString" else geometry.get("coordinates", [])
    for line in lines:
        for a, b in zip(line, line[1:]):
            length = km_between(a, b)
            steps = max(1, int(length / STEP_KM))
            for i in range(steps):
                t = (i + 0.5) / steps
                x, y = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
                km_in_cell[(math.floor(x / CELL), math.floor(y / CELL))] += length / steps

mid = {1: "02-15", 2: "05-15", 3: "08-15", 4: "11-15"}
written = 0
with open(out, "w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["date", "latitude", "longitude", "weight"])
    for (cx, cy), km in sorted(km_in_cell.items()):
        if cx % parts != part:
            continue
        lon, lat = (cx + 0.5) * CELL, (cy + 0.5) * CELL
        for year in years:
            for day in mid.values():
                writer.writerow([f"{year}-{day}", f"{lat:.3f}", f"{lon:.3f}", f"{km:.2f}"])
                written += 1
print(f"{len(km_in_cell)} cells, {sum(km_in_cell.values()):.0f} km of fault, {written} rows")
