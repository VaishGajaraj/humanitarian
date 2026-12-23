"""Rebuild the private village outlines from Yale's public report, into local/.

The repository never holds a position, so every rerun of the village tests starts by
rebuilding ``local/aois.geojson``. This script does that from two inputs:

* the text of Yale HRL's March 2026 razing report (``pdftotext -layout report.pdf
  report.txt``). Its Appendix F lists the 41 communities in the order of
  ``data/events_yale_hrl_2024.csv``, with a point and a count of VIIRS detections each;
* optionally ``--points``, a CSV you copied by hand from another report into a local/
  folder, with columns ``event_id,lat,lon`` and, if the report has it, ``thermal`` (1 if
  the report's own fire check found a detection, else 0).

Each outline is a disc of 200 m radius (amendment 3 of docs/preregistration.md). Control
rows (``pl21-NN``, ``pk22-NN`` and so on) get the disc of the burned row with the same number.
It also writes ``source_thermal.csv`` for ``fire_check.py summary --source-thermal`` and
``pattern_of_life.csv`` (the report's No, Reduced or Yes per community). All output must
be under local/. Only counts are printed.

    python sudan_radar/scripts/build_aois.py --report-text sudan_radar/local/yale/report.txt \\
        --points sudan_radar/local/yale/kutum_points.csv --out sudan_radar/local
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from pathlib import Path

RADIUS_M = 200.0
EXPECTED = 41
# name, latitude, longitude, VIIRS count within 2 km, razing frequency, pattern of life
ROW = re.compile(r"^\s*(\S.*?)\s{2,}(\d{1,2}\.\d{4,})\s+(\d{1,2}\.\d{4,})\s+(\d+)\s+(\d+)\s+(No|Yes|Reduced)\b", re.M)


def parse_appendix(text: str) -> list[dict]:
    """The community rows of Appendix F, in the report's order. Names are not kept."""

    return [{"lat": float(m[2]), "lon": float(m[3]), "viirs": int(m[4]), "times": int(m[5]), "life": m[6]}
            for m in ROW.finditer(text)]


def disc(lon: float, lat: float, radius_m: float = RADIUS_M, corners: int = 64) -> dict:
    """A closed GeoJSON polygon whose corners lie ``radius_m`` from the point."""

    dlat = radius_m / 110_570.0
    dlon = radius_m / (111_320.0 * math.cos(math.radians(lat)))
    ring = [[lon + dlon * math.cos(2 * math.pi * i / corners), lat + dlat * math.sin(2 * math.pi * i / corners)]
            for i in range(corners)]
    return dict(type="Polygon", coordinates=[ring + [ring[0]]])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--report-text", type=Path, required=True)
    parser.add_argument("--points", type=Path, default=None)
    parser.add_argument("--out", type=Path, required=True, help="a local/ folder")
    args = parser.parse_args(argv)
    for name, path in (("--out", args.out), ("--points", args.points)):
        if path is not None and "local" not in path.resolve().parts:
            parser.error(f"{name} must be under a local/ folder, since it holds positions")

    rows = parse_appendix(args.report_text.read_text(encoding="utf-8"))
    if len(rows) != EXPECTED:
        raise SystemExit(f"found {len(rows)} community rows in the report text, expected {EXPECTED}; nothing written")
    points: dict[str, tuple[float, float]] = {}
    thermal: dict[str, int] = {}
    life: dict[str, str] = {}
    for n, row in enumerate(rows, 1):
        for prefix in ("yhrl24", "pl21", "pl20"):
            points[f"{prefix}-{n:02d}"] = (row["lon"], row["lat"])
        thermal[f"yhrl24-{n:02d}"] = int(row["viirs"] > 0)
        life[f"yhrl24-{n:02d}"] = row["life"]
    if args.points is not None:
        with args.points.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                prefix, _, number = row["event_id"].rpartition("-")
                for p in ((prefix, "pk22", "pk21") if prefix == "yk24" else (prefix,)):
                    points[f"{p}-{number}"] = (float(row["lon"]), float(row["lat"]))
                if row.get("thermal", "") != "":
                    thermal[row["event_id"]] = int(row["thermal"])

    args.out.mkdir(parents=True, exist_ok=True)
    features = [{"type": "Feature", "properties": {"event_id": k}, "geometry": disc(*v)} for k, v in points.items()]
    (args.out / "aois.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": features}))
    for name, column, table in (("source_thermal.csv", "thermal", thermal), ("pattern_of_life.csv", "life", life)):
        with (args.out / name).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["event_id", column])
            writer.writerows(table.items())
    print(json.dumps({"report_rows": len(rows), "outlines": len(points), "with_a_detection": sum(thermal.values()),
                      "fire_checks": len(thermal), "no_visible_life": sum(v == "No" for v in life.values())}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
