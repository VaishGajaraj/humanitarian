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


def grid_cells(geometry, cell: float) -> list:
    """Square cells of ``cell`` degrees on a global grid that share some area with the
    geometry (a cell that only touches the border is left out)."""

    import math

    from shapely.geometry import box

    west, south, east, north = geometry.bounds
    x0, y0 = math.floor(west / cell) * cell, math.floor(south / cell) * cell
    cells = []
    y = y0
    while y < north:
        x = x0
        while x < east:
            square = box(x, y, x + cell, y + cell)
            if square.intersects(geometry) and square.intersection(geometry).area > 0:
                cells.append(square)
            x += cell
        y += cell
    return cells
