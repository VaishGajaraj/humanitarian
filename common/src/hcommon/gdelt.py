"""GDELT 1.0 daily event files: fetch, keep a narrow slice, count it.

GDELT (Leetaru and Schrodt 2013) codes news articles into dated, located events with
CAMEO codes, by machine. Terms (gdeltproject.org/about.html): "available for unlimited
and unrestricted use"; any use or redistribution must cite the GDELT Project and link to
gdeltproject.org.

Each daily export (data.gdeltproject.org/events/YYYYMMDD.export.CSV.zip, from 1 April
2013) is a tab-separated file with 58 columns and no header. A day is fetched, filtered
in memory to the CAMEO root codes and the lon/lat box asked for, and written as a small
TSV in a local (git-ignored) folder; the zip itself is not kept. Article URLs are not
kept either: only counts ever leave the local folder.
"""

from __future__ import annotations

import csv
import io
import json
import os
import zipfile
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from .http import fetch

DAILY_URL = "https://data.gdeltproject.org/events/{day:%Y%m%d}.export.CSV.zip"
FIRST_DAILY = date(2013, 4, 1)

# 0-based column positions in the 58-column GDELT 1.0 export (GDELT-Data_Format_Codebook).
COL = {"sqldate": 1, "is_root": 25, "event_code": 26, "root_code": 28, "num_articles": 33,
       "geo_type": 49, "country": 51, "adm1": 52, "lat": 53, "lon": 54, "feature": 55, "dateadded": 56}
KEPT = ("sqldate", "dateadded", "root_code", "event_code", "is_root", "num_articles", "geo_type",
        "country", "adm1", "lat", "lon", "feature")

# GDELT action-location types: 1 country, 2 US state, 3 US city, 4 world city or landmark,
# 5 world state (first-order division).
TOWN_TYPES = (3, 4)


@dataclass(frozen=True)
class GdeltEvent:
    day: date
    added: date
    root_code: str
    geo_type: int
    lat: float
    lon: float
    feature: str


def days(first: date, last: date):
    d = max(first, FIRST_DAILY)
    while d <= last:
        yield d
        d += timedelta(days=1)


def _day(text: str) -> date | None:
    if len(text) != 8 or not text.isdigit():
        return None
    try:
        return date(int(text[:4]), int(text[4:6]), int(text[6:]))
    except ValueError:
        return None


def filter_rows(lines, *, roots: tuple[str, ...], box: tuple[float, float, float, float]):
    """Rows (as dicts of KEPT fields) whose root code is in ``roots`` and whose action
    location lies in ``box`` = (west, south, east, north)."""

    west, south, east, north = box
    root = COL["root_code"]
    for line in lines:
        head = line.split("\t", root + 1)  # cheap first look: most rows are not fighting
        if len(head) <= root or head[root] not in roots:
            continue
        f = line.rstrip("\n").split("\t")
        if len(f) < 57:
            continue
        try:
            lat, lon = float(f[COL["lat"]]), float(f[COL["lon"]])
        except ValueError:
            continue
        if west <= lon < east and south <= lat < north:
            yield {k: f[COL[k]] for k in KEPT}


def check_slice(out_dir: Path, *, roots, box) -> None:
    """Record which codes and box a local folder holds, and refuse a different request:
    the daily files do not say what was filtered out, so reusing a folder with other
    settings would quietly return the old slice."""

    want = {"roots": sorted(roots), "box": [float(v) for v in box]}
    record = out_dir / "slice.json"
    if record.exists():
        have = json.loads(record.read_text())
        if have != want:
            raise ValueError(f"{out_dir} holds {have}, not {want}; use another folder")
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = record.with_suffix(f".{os.getpid()}.part")
    tmp.write_text(json.dumps(want))
    tmp.replace(record)


def fetch_day(day: date, out_dir: Path, *, roots: tuple[str, ...], box, fetcher=fetch) -> dict:
    """Fetch one day, keep the slice, write ``out_dir/YYYY/YYYYMMDD.tsv``. A day already
    written is skipped; a folder that holds another slice is refused (``check_slice``). A day GDELT does not have (404) is recorded as missing."""

    import urllib.error

    check_slice(out_dir, roots=roots, box=box)
    target = out_dir / f"{day:%Y}" / f"{day:%Y%m%d}.tsv"
    if target.exists():
        return {"day": day.isoformat(), "status": "cached"}
    try:
        raw = fetcher(DAILY_URL.format(day=day), timeout=300)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return {"day": day.isoformat(), "status": "missing"}
        raise
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        text = z.read(z.namelist()[0]).decode("utf-8", "replace")
    rows = list(filter_rows(text.splitlines(), roots=roots, box=box))
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".part")
    with tmp.open("w", newline="") as handle:
        w = csv.DictWriter(handle, fieldnames=KEPT, delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    tmp.replace(target)
    return {"day": day.isoformat(), "status": "fetched", "lines": text.count("\n"), "kept": len(rows)}


def read_events(out_dir: Path, first: date, last: date, *, geo_types=TOWN_TYPES, max_lag_days: int = 30):
    """Kept rows for event dates in [first, last] (from files added up to ``last`` plus
    ``max_lag_days``), placed at a town or landmark, whose event date is at most
    ``max_lag_days`` before the day the row was added."""

    out = []
    for f in sorted(out_dir.glob("*/*.tsv")):
        with f.open(newline="") as handle:
            for r in csv.DictReader(handle, delimiter="\t"):
                try:
                    geo = int(r["geo_type"])
                except ValueError:
                    continue
                if geo not in geo_types:
                    continue
                day, added = _day(r["sqldate"]), _day(r["dateadded"])
                if day is None or added is None or not first <= day <= last:
                    continue
                if not 0 <= (added - day).days <= max_lag_days:
                    continue
                out.append(GdeltEvent(day, added, r["root_code"], geo, float(r["lat"]), float(r["lon"]),
                                      r["feature"]))
    return out


def dedupe(events) -> list[GdeltEvent]:
    """One event per (event date, location feature id, root code); the first seen is kept."""

    seen, out = set(), []
    for e in events:
        key = (e.day, e.feature or f"{e.lat:.4f},{e.lon:.4f}", e.root_code)
        if key not in seen:
            seen.add(key)
            out.append(e)
    return out
