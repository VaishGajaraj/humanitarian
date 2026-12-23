"""Free radar over the sea: the coverage ledger for sea zones instead of countries.

    python gapwatch/scripts/sea_ledger.py --zones gapwatch/data/sea_zones.csv \
        --from-year 2019 --local gapwatch/local --out gapwatch/ledger/sea

The land ledgers ask how much of a country free Sentinel-1 radar looked at each quarter.
At sea the same question decides where open radar can find ships at all: Global Fishing
Watch detects vessels in Sentinel-1 scenes, so a zone the satellite skipped is a zone
where no open radar detection was possible. This counts, per zone and quarter, the share
of 0.25 degree sea squares with fewer than three Sentinel-1 passes (Microsoft Planetary
Computer, the same counting as `gapwatch ledger`).

Zones are coarse boxes from a CSV (id, name, west, south, east, north, why) with land cut
out using Natural Earth's 10m outlines. Any zone list works. Output is counts per zone
and quarter only: no scenes, ships or positions.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gapwatch import boundaries, catalogue, ledger  # noqa: E402
from gapwatch.watchlist import Area  # noqa: E402


def load_zones(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(line for line in handle if not line.startswith("#")))
    for row in rows:
        for key in ("west", "south", "east", "north"):
            row[key] = float(row[key])
        if not (row["west"] < row["east"] and row["south"] < row["north"]):
            raise ValueError(f"zone {row['id']} has an empty box")
    return rows


def sea_geometry(zone: dict, land) -> object:
    """The zone's box with land removed."""

    from shapely.geometry import box

    return box(zone["west"], zone["south"], zone["east"], zone["north"]).difference(land)


def saved_as(zone: dict) -> str:
    """The name a finished zone is saved under. It carries a fingerprint of the zone's box,
    so a zone whose box was redrawn under the same id is counted again, not reused."""

    box_ = ",".join(f"{zone[key]:g}" for key in ("west", "south", "east", "north"))
    return f"planetary:sea2:{hashlib.sha256(box_.encode()).hexdigest()[:12]}"


def land_union(local: Path, fetch=None):
    from shapely.ops import unary_union

    countries = boundaries.load_countries(local / boundaries.cache_name("10m"), fetch=fetch, resolution="10m")
    return unary_union(list(countries.values()))


def main(argv=None, *, transport=None, fetch_boundaries=None, today=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--zones", type=Path, required=True)
    parser.add_argument("--areas", default="", help="comma-separated zone ids; default all")
    parser.add_argument("--from-year", type=int, default=2019)
    parser.add_argument("--to-year", type=int, default=None)
    parser.add_argument("--cell", type=float, default=0.25)
    parser.add_argument("--local", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)

    today = today or date.today()
    transport = transport or catalogue.default_transport
    zones = load_zones(args.zones)
    wanted = {z.strip() for z in args.areas.split(",") if z.strip()}
    if wanted:
        zones = [z for z in zones if z["id"] in wanted]
    land = land_union(args.local, fetch_boundaries)
    years = range(args.from_year, (args.to_year or today.year) + 1)
    rows, provenance, failed = [], [], []
    for zone in zones:
        area = Area(zone["id"], zone["name"], 0.0, "sea zone", zone["why"])
        saved = ledger.load_area(args.out, zone["id"], archive=saved_as(zone), years=years, cell=args.cell, today=today)
        if saved is not None:
            zone_rows, zone_prov = saved
        else:
            try:
                zone_rows, zone_prov = ledger.rows_for_area(area, sea_geometry(zone, land), years, cell=args.cell,
                                                            transport=transport, today=today, only_touching=True)
            except Exception as error:  # an archive outage loses this zone, named, not the run
                failed.append(zone["id"])
                print(f"{zone['id']}: failed ({type(error).__name__}); left out", file=sys.stderr)
                continue
            ledger.save_area(args.out, zone["id"], zone_rows, zone_prov, archive=saved_as(zone), years=years,
                             cell=args.cell, today=today)
        print(f"{zone['id']}: {len(zone_rows)} quarters", file=sys.stderr)
        rows += zone_rows
        provenance += zone_prov
    meta = {"ran_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "catalogue": "Microsoft Planetary Computer STAC (sentinel-1-grd)", "source": "sentinel-1",
            "cell_degrees": args.cell, "minimum": 3, "years": [years.start, years.stop - 1],
            "outlines": "10m (land removed from each zone)", "zones": str(args.zones), "search_failed": failed}
    print(str(ledger.write(rows, ledger.dark_spells(rows), meta, provenance, args.out)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
