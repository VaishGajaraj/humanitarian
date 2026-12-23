"""Country outlines from Natural Earth, downloaded on first use into a local cache.

Outlines are public, but they never go into the repository or the report: only the
country code and aggregate numbers do.
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

_BASE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
NATURAL_EARTH_URLS = {scale: f"{_BASE}ne_{scale}_admin_0_countries.geojson" for scale in ("110m", "50m", "10m")}
NATURAL_EARTH_URL = NATURAL_EARTH_URLS["110m"]


def cache_name(resolution: str = "110m") -> str:
    """File name of the cached outlines at this Natural Earth scale."""

    if resolution not in NATURAL_EARTH_URLS:
        raise ValueError(f"no Natural Earth outlines at {resolution!r}; pick one of {sorted(NATURAL_EARTH_URLS)}")
    return f"ne_{resolution}_admin_0_countries.geojson"


def load_countries(cache: Path, *, fetch=None, resolution: str = "110m") -> dict:
    """Map of ISO3 code to a shapely geometry, from Natural Earth at `resolution`
    (110m is coarse and drops small islands and coasts; 10m is the finest)."""

    from shapely.geometry import shape

    cache_name(resolution)  # refuse an unknown scale before any download
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        if fetch is None:
            def fetch(url):
                with urllib.request.urlopen(url, timeout=120) as response:  # noqa: S310 (fixed https host)
                    return response.read()
        cache.write_bytes(fetch(NATURAL_EARTH_URLS[resolution]))
    data = json.loads(cache.read_text(encoding="utf-8"))
    countries = {}
    for feature in data["features"]:
        props = feature["properties"]
        for key in ("ISO_A3", "ADM0_A3"):
            code = str(props.get(key) or "").upper()
            if len(code) == 3 and code != "-99" and code not in countries:
                countries[code] = shape(feature["geometry"])
                break  # one code per country, or a loop over the map would count it twice
    return countries


# The grid is shared with the other studies; see common/src/hcommon/grid.py.
from hcommon.grid import grid_cells, parts, search_boxes  # noqa: E402,F401
