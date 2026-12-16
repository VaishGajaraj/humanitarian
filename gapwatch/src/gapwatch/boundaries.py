"""Country outlines from Natural Earth, downloaded on first use into a local cache.

Outlines are public, but they never go into the repository or the report: only the
country code and aggregate numbers do.
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

NATURAL_EARTH_URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
    "ne_110m_admin_0_countries.geojson"
)


def load_countries(cache: Path, *, fetch=None) -> dict:
    """Map of ISO3 code to a shapely geometry."""

    from shapely.geometry import shape

    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        if fetch is None:
            def fetch(url):
                with urllib.request.urlopen(url, timeout=120) as response:  # noqa: S310 (fixed https host)
                    return response.read()
        cache.write_bytes(fetch(NATURAL_EARTH_URL))
    data = json.loads(cache.read_text(encoding="utf-8"))
    countries = {}
    for feature in data["features"]:
        props = feature["properties"]
        for key in ("ISO_A3", "ADM0_A3"):
            code = str(props.get(key) or "").upper()
            if len(code) == 3 and code != "-99" and code not in countries:
                countries[code] = shape(feature["geometry"])
    return countries


def parts(geometry) -> list:
    """The polygons of a geometry, one by one."""

    return list(getattr(geometry, "geoms", [geometry]))


def search_boxes(geometry, *, max_width: float = 60.0) -> list[tuple]:
    """Search boxes that together cover the geometry, none wider than ``max_width``
    degrees. A country whose parts sit on both sides of the date line (Russia, Fiji)
    would otherwise get one box around the whole globe."""

    import math

    boxes = []
    for part in parts(geometry):
        west, south, east, north = part.bounds
        pieces = max(1, math.ceil((east - west) / max_width))
        step = (east - west) / pieces
        for i in range(pieces):
            box_ = (west + i * step, south, east if i == pieces - 1 else west + (i + 1) * step, north)
            if box_ not in boxes:
                boxes.append(box_)
    return boxes


def grid_cells(geometry, cell: float) -> list:
    """Square cells of ``cell`` degrees on a global grid that share some area with the
    geometry (a cell that only touches the border is left out). Each part of the
    geometry is gridded on its own, so a country across the date line is not gridded
    around the whole globe."""

    import math

    from shapely.geometry import box

    seen, cells = set(), []
    for part in parts(geometry):
        west, south, east, north = part.bounds
        i0, j0 = math.floor(west / cell), math.floor(south / cell)
        j = j0
        while j * cell < north:
            i = i0
            while i * cell < east:
                if (i, j) not in seen:
                    square = box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell)
                    if square.intersects(geometry) and square.intersection(geometry).area > 0:
                        seen.add((i, j))
                        cells.append(square)
                i += 1
            j += 1
    return cells
