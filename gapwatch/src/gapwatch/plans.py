"""ESA's published Sentinel-1 acquisition plans: reading them and counting planned passes.

ESA publishes, for each Sentinel-1 satellite, a rolling series of KML files, each
covering about three weeks ahead from its publication. Every placemark is one planned
datatake: satellite, mode, start and stop, relative orbit and the ground footprint.

Read with ``read_plan`` and combined with ``combine``, the plans can be counted on the
same grid and with the same rule as the archive (``coverage.looks_per_cell``), so a
planned quarter and an imaged one compare like for like. That gives two uses:
forecasting which countries the coming weeks will leave without a pass, and checking,
for a window already past, whether the plan said what the archive later shows.

The plan files hold footprints only, no people or places, but they stay in a git-ignored
local folder like every other source file; only per-country counts leave.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from . import catalogue

KML = "{http://www.opengis.net/kml/2.2}"
WINDOW = re.compile(r"Planned from (\S+) to (\S+)")
IMAGING_MODES = ("IW", "EW", "SM")


@dataclass
class Plan:
    satellite: str
    published_from: datetime
    until: datetime
    datatakes: list[dict]


def read_plan(data: bytes, *, name: str = "") -> Plan:
    """One plan file: its window and its datatakes as archive-like items (``day``,
    ``pass``, ``platform``, ``mode``, ``start``, ``geometry``)."""

    from shapely.geometry import Polygon, mapping

    root = ET.fromstring(data)
    title = root.findtext(f"{KML}Document/{KML}name") or ""
    window = WINDOW.search(title)
    if not window:
        raise ValueError(f"{name or 'plan'}: no 'Planned from ... to ...' window in its name")
    start, end = (datetime.fromisoformat(value) for value in window.groups())
    datatakes, satellites = [], set()
    for placemark in root.iter(f"{KML}Placemark"):
        fields = {d.get("name"): (d.findtext(f"{KML}value") or "").strip() for d in placemark.iter(f"{KML}Data")}
        text = placemark.findtext(f".//{KML}coordinates")
        if not text or "ObservationTimeStart" not in fields:
            continue
        ring = [tuple(float(v) for v in point.split(",")[:2]) for point in text.split()]
        if len(ring) < 4:
            continue
        if ring[0] != ring[-1]:
            ring.append(ring[0])
        begun = datetime.fromisoformat(fields["ObservationTimeStart"])
        satellite = fields.get("SatelliteId", "")
        satellites.add(satellite)
        datatakes.append({
            "day": begun.date(), "start": begun, "platform": satellite, "mode": fields.get("Mode", ""),
            "datatake": fields.get("DatatakeId", ""),
            "pass": (begun.date(), satellite, fields.get("OrbitRelative", "")),
            "geometry": catalogue.split_at_date_line(mapping(Polygon(ring))),
        })
    satellite = next(iter(satellites)) if len(satellites) == 1 else "+".join(sorted(satellites))
    return Plan(satellite, start, end, datatakes)


def read_plans(paths: list[Path]) -> list[Plan]:
    return [read_plan(path.read_bytes(), name=path.name) for path in paths]


def combine(plans: list[Plan], *, modes=IMAGING_MODES) -> list[dict]:
    """One list of datatakes from overlapping plan files. Each satellite's newer file
    replaces older ones for the time it covers, so a datatake that a later plan dropped or
    moved is not counted twice. Some newer files are short (a few days): past such a
    file's end, the older plan that still reaches further counts again."""

    by_satellite: dict[str, list[Plan]] = {}
    for plan in plans:
        by_satellite.setdefault(plan.satellite, []).append(plan)
    kept = []
    for series in by_satellite.values():
        series.sort(key=lambda p: p.published_from)
        for i, plan in enumerate(series):
            newer = [(p.published_from, p.until) for p in series[i + 1:]]
            kept += [d for d in plan.datatakes
                     if plan.published_from <= d["start"] < plan.until and (not modes or d["mode"] in modes)
                     and not any(begin <= d["start"] < end for begin, end in newer)]
    return kept


def in_window(datatakes: list[dict], first: date, last: date) -> list[dict]:
    return [d for d in datatakes if first <= d["day"] <= last]


def covered_until(plans: list[Plan]) -> dict[str, datetime]:
    """For each satellite, how far ahead its newest plan reaches."""

    out: dict[str, datetime] = {}
    for plan in plans:
        out[plan.satellite] = max(out.get(plan.satellite, plan.until), plan.until)
    return out


def holes(plans: list[Plan], first: date, last: date) -> dict[str, list[list[str]]]:
    """For each satellite, the stretches of the window that no plan file covers. In such a
    stretch no pass is counted, which would read as a gap in the radar when it is only a
    missing file. The last day counts as covered if a plan reaches 18:00 on it, because
    ESA's files end in the evening."""

    begin = datetime(first.year, first.month, first.day)
    finish = datetime(last.year, last.month, last.day, 18)
    out: dict[str, list[list[str]]] = {}
    for satellite in sorted({plan.satellite for plan in plans}):
        reached, missing = begin, []
        for start, until in sorted((p.published_from, p.until) for p in plans if p.satellite == satellite):
            if start > reached and reached < finish:
                missing.append([reached.isoformat(), min(start, finish).isoformat()])
            reached = max(reached, until)
        if reached < finish:
            missing.append([reached.isoformat(), finish.isoformat()])
        if missing:
            out[satellite] = missing
    return out


def count_by_country(items: list[dict], outlines: dict, *, cell: float = 0.25, minimum: int = 1,
                     countries=None) -> list[dict]:
    """Per country: grid cells, share of cells with no pass, share below ``minimum``
    passes and the number of distinct passes, on the ledger's grid and rule."""

    from . import boundaries, coverage
    from shapely.geometry import shape

    shapes = [shape(item["geometry"]) for item in items]
    rows = []
    for iso3 in sorted(countries or outlines):
        geometry = outlines.get(iso3)
        if geometry is None:
            continue
        cells = boundaries.grid_cells(geometry, cell)
        if not cells:
            continue
        near = [item for item, footprint in zip(items, shapes) if footprint.intersects(geometry)]
        summary = coverage.summarise(coverage.looks_per_cell(near, cells), minimum=minimum)
        rows.append({"iso3": iso3, "cells": summary["cells"], "share_with_none": summary["share_with_none"],
                     "share_below_minimum": summary["share_below_minimum"], "minimum": minimum,
                     "passes": len({item["pass"] for item in near})})
    return rows


def archive_items(geometry, first: date, last: date, *, transport, source=catalogue.RADAR) -> tuple[list[dict], list]:
    """The archive's scenes over one country in a window, each counted once, to set
    beside the plan for the same window."""

    import json

    from . import boundaries

    items, seen, records = [], set(), []
    for box_ in boundaries.search_boxes(geometry):
        found, record = catalogue.search_split(source, box_, first, last, transport=transport)
        records.append(record)
        for item in found:
            key = (item["pass"], json.dumps(item["geometry"], sort_keys=True))
            if key not in seen:
                seen.add(key)
                items.append(item)
    return items, records
