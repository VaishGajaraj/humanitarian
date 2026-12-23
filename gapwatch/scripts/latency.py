"""Days from each conflict event to the first free image of its place, per country and year.

    python gapwatch/scripts/latency.py --events gapwatch/local/ucdp/GEDEvent_v26_1.csv \
        --areas SDN,UKR,MMR --from-year 2019 --to-year 2025 --local gapwatch/local \
        --out gapwatch/ledger/latency

Pre-registered in `gapwatch/docs/preregistration_latency.md`. Events: single-day UCDP events
placed at the spot or within 25 km (where_prec 1 or 2). Scenes: Sentinel-1 GRD (radar) and
Sentinel-2 L2A at 30% cloud or less (optical), Microsoft Planetary Computer, searched over
each country for the event's year and the next. Scene lists are cached in --local. Only
summaries per country, year and sensor are written.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gapwatch import boundaries, catalogue, latency, ledger  # noqa: E402
from hcommon.events import Event, place_in_areas  # noqa: E402

UCDP_NAMES = {"SDN": "Sudan", "UKR": "Ukraine", "MMR": "Myanmar (Burma)", "PHL": "Philippines"}
HORIZON = 120


def read_ucdp(path: Path, countries: set[str], years: range) -> dict:
    """Single-day events placed within 25 km, grouped by UCDP country name and year."""

    out = {}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["country"] not in countries or int(row["year"]) not in years:
                continue
            if row["date_start"][:10] != row["date_end"][:10] or row["where_prec"] not in ("1", "2"):
                continue
            ev = Event(date.fromisoformat(row["date_start"][:10]), float(row["latitude"]), float(row["longitude"]),
                       float(row["best"] or 0))
            out.setdefault((row["country"], int(row["year"])), []).append(ev)
    return out


def full_wait(events: list[Event], today: date, horizon: int = HORIZON) -> list[Event]:
    """The events whose whole waiting window has passed. A more recent event with no image
    yet has not waited ``horizon`` days, so counting it as "no image" would invent a gap."""

    return [e for e in events if e.day + timedelta(days=horizon) < today]


def cached_items(local: Path, iso3: str, source, year: int, geometry, transport, today: date) -> list[dict]:
    """The year's scenes, from the local cache if it was saved after the year had ended.
    A list saved mid-year misses the scenes taken since, so it is fetched again."""

    path = local / "latency_cache" / f"{iso3}_{source.key}_{year}.json"
    saved = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).date() if path.exists() else None
    if saved and (saved.year > year or saved == today):
        items = json.loads(path.read_text())
    else:
        items, _ = ledger.year_items(geometry, year, source=source, transport=transport)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps([{"day": str(i["day"]), "geometry": i["geometry"]} for i in items]))
        items = json.loads(path.read_text())
    return items


def main(argv=None, *, transport=None, today=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--events", type=Path, required=True)
    p.add_argument("--areas", default="SDN,UKR,MMR")
    p.add_argument("--from-year", type=int, default=2019)
    p.add_argument("--to-year", type=int, default=2025)
    p.add_argument("--local", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args(argv)
    transport = transport or catalogue.default_transport
    today = today or date.today()
    codes = [c.strip() for c in args.areas.split(",") if c.strip()]
    years = range(args.from_year, args.to_year + 1)
    events = read_ucdp(args.events, {UCDP_NAMES[c] for c in codes}, years)
    outlines = boundaries.load_countries(args.local / "ne_110m_admin_0_countries.geojson")
    rows, lags = [], {}
    for iso3 in codes:
        geometry = outlines[iso3]
        for source in (catalogue.RADAR, catalogue.OPTICAL):
            for year in years:
                evs = events.get((UCDP_NAMES[iso3], year), [])
                # Keep events inside the outline used for the search, so a scene can hold them.
                grouped, _ = place_in_areas(evs, {iso3: geometry})
                evs = full_wait(grouped.get(iso3, []), today)
                items = cached_items(args.local, iso3, source, year, geometry, transport, today)
                if year < today.year:
                    items = items + cached_items(args.local, iso3, source, year + 1, geometry, transport, today)
                values = latency.first_look_days(evs, items, horizon=HORIZON)
                lags[(iso3, source.key, year)] = latency.censored(values, HORIZON)
                rows.append({"iso3": iso3, "year": year, "sensor": source.key,
                             **latency.summary(values, HORIZON)})
                print(f"{iso3} {source.key} {year}: {rows[-1]}", file=sys.stderr)

    def pooled(iso3, sensor, ys):
        return [v for y in ys for v in lags.get((iso3, sensor, y), [])]

    test, control = range(2022, 2026), range(2019, 2022)
    tests = {}
    if {"SDN", "UKR"} <= set(codes):
        h1 = latency.ratio_of_medians(pooled("SDN", "sentinel-1", test), pooled("UKR", "sentinel-1", test))
        h2 = latency.ratio_of_medians(pooled("SDN", "sentinel-2", test), pooled("UKR", "sentinel-2", test))
        ctl = latency.ratio_of_medians(pooled("SDN", "sentinel-1", control), pooled("UKR", "sentinel-1", control))
        tests = {
            "H1_radar_ratio_2022_2025": {**h1, "passed": h1["ratio"] >= 3 and h1["low"] > 1},
            "H2_optical_ratio_2022_2025": {**h2, "passed": h2["low"] <= 1},
            "control_radar_ratio_2019_2021": {**ctl, "expected_below_3": ctl["ratio"] < 3},
        }
        for (name, sensor, ys) in (("SDN", "sentinel-1", test), ("UKR", "sentinel-1", test), ("SDN", "sentinel-2", test),
                                   ("UKR", "sentinel-2", test), ("SDN", "sentinel-1", control), ("UKR", "sentinel-1", control)):
            tests[f"pooled_{name}_{sensor}_{ys.start}_{ys.stop - 1}"] = latency.summary(pooled(name, sensor, ys))
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "latency.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["iso3", "year", "sensor", "events", "median", "q1", "q3", "share_censored"])
        w.writeheader()
        w.writerows(rows)
    meta = {"ran_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "events": "UCDP GED 26.1, single-day, where_prec 1-2", "horizon_days": HORIZON,
            "catalogue": "Microsoft Planetary Computer: sentinel-1-grd; sentinel-2-l2a <=30% cloud",
            "preregistration": "gapwatch/docs/preregistration_latency.md"}
    (args.out / "tests.json").write_text(json.dumps({"meta": meta, "tests": tests}, indent=1) + "\n")
    print(json.dumps(tests, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
