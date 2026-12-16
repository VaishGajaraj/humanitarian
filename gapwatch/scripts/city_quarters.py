"""Turn Natural Earth's populated places into one row per city per quarter, weighted by
population, so `gapwatch exposure` counts how many city-dwellers lived where free radar
was dark.

    python scripts/city_quarters.py local/cities/ne_places.geojson local/cities/part0.csv 2021,2022,2023 0 6

The last two arguments are optional: write only part i of n, split by country code, so
the run can go in parallel. Reads and writes only inside a folder named local, because
the output holds every city's position."""
import csv
import json
import sys
from pathlib import Path

source, out = Path(sys.argv[1]), Path(sys.argv[2])
years = [int(y) for y in sys.argv[3].split(",")]
part, parts = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 1)
if "local" not in source.resolve().parts or "local" not in out.resolve().parts:
    raise SystemExit("both files must sit in a folder named local")
places = json.load(open(source))["features"]
codes = sorted({f["properties"]["adm0_a3"] for f in places})
mine = set(codes[part::parts])
mid = {1: "02-15", 2: "05-15", 3: "08-15", 4: "11-15"}
written = 0
with open(out, "w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["date", "latitude", "longitude", "weight"])
    for feature in places:
        p = feature["properties"]
        if p["adm0_a3"] not in mine or not p.get("pop_max"):
            continue
        for year in years:
            for day in mid.values():
                writer.writerow([f"{year}-{day}", p["latitude"], p["longitude"], p["pop_max"]])
                written += 1
print(f"{written} city-quarters")
