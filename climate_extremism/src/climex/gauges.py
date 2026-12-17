"""Open rain gauges: how many station-days of rainfall GHCN-Daily holds for an area.

Reads NOAA's GHCN-Daily station list and inventory from its public AWS bucket, keeps
stations inside the study areas that reported rainfall (PRCP) at any time since the
study's first year, then reads each station's file and counts days with a PRCP value
per year and month. Station positions stay in the local cache; only counts per area
and season year leave.
"""

from __future__ import annotations

import csv
import io
from collections import defaultdict
from pathlib import Path

from hcommon import s3
from hcommon.http import fetch, fetch_cached

BUCKET = "noaa-ghcn-pds"


def parse_stations(text: str) -> dict[str, tuple[float, float]]:
    """GHCN-Daily ghcnd-stations.txt: ID in columns 1-11, latitude 13-20, longitude 22-30."""

    stations = {}
    for line in text.splitlines():
        if len(line) < 30:
            continue
        stations[line[0:11]] = (float(line[21:30]), float(line[12:20]))  # (lon, lat)
    return stations


def parse_inventory(text: str, element: str = "PRCP") -> dict[str, tuple[int, int]]:
    """ghcnd-inventory.txt: ID 1-11, element 32-35, first year 37-40, last year 42-45."""

    spans = {}
    for line in text.splitlines():
        if len(line) >= 45 and line[31:35] == element:
            spans[line[0:11]] = (int(line[36:40]), int(line[41:45]))
    return spans


def stations_in_areas(stations: dict, spans: dict, outlines: dict, first_year: int) -> dict[str, list[str]]:
    """Area key to the station IDs inside it that reported PRCP at some time from
    ``first_year`` on."""

    from shapely import contains_xy

    found = defaultdict(list)
    ids = [s for s in stations if s in spans and spans[s][1] >= first_year]
    xs = [stations[s][0] for s in ids]
    ys = [stations[s][1] for s in ids]
    for key, geometry in outlines.items():
        inside = contains_xy(geometry, xs, ys)
        found[key] = sorted(s for s, ok in zip(ids, inside) if ok)
    return dict(found)


def station_days(csv_bytes: bytes, first_year: int, last_year: int) -> dict[tuple[int, int], int]:
    """(year, month) to the number of days with a PRCP value, from a by_station CSV
    (ID, DATE as YYYYMMDD, ELEMENT, DATA_VALUE, M_FLAG, Q_FLAG, S_FLAG, OBS_TIME).
    Values that failed a quality check (a Q flag) are not counted."""

    counts: dict[tuple[int, int], int] = defaultdict(int)
    reader = csv.reader(io.StringIO(csv_bytes.decode("utf-8", errors="replace")))
    for row in reader:
        if len(row) < 6 or row[2] != "PRCP" or not row[1][:4].isdigit():
            continue
        year, month = int(row[1][:4]), int(row[1][4:6])
        if first_year <= year <= last_year and row[3] not in ("", "-9999") and not row[5].strip():
            counts[(year, month)] += 1
    return dict(counts)


def load_metadata(cache: Path, *, fetcher=fetch):
    stations = fetch_cached(s3.object_url(BUCKET, "ghcnd-stations.txt"), cache / "ghcnd-stations.txt", fetcher=fetcher)
    inventory = fetch_cached(s3.object_url(BUCKET, "ghcnd-inventory.txt"), cache / "ghcnd-inventory.txt", fetcher=fetcher)
    return parse_stations(stations.read_text()), parse_inventory(inventory.read_text())


def station_counts(station: str, cache: Path, first_year: int, last_year: int, *, fetcher=fetch):
    path = fetch_cached(s3.object_url(BUCKET, f"csv/by_station/{station}.csv"), cache / "by_station" / f"{station}.csv",
                        fetcher=fetcher)
    return station_days(path.read_bytes(), first_year, last_year)
