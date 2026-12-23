"""Median Sentinel-2 NDVI over clear pixels in a disc, for a date window.

Reads Sentinel-2 L2A from Microsoft's Planetary Computer (free, anonymous token): for
every scene in the window it reads only the small window around the disc from the
red (B04), near-infrared (B08) and scene classification (SCL) bands, keeps pixels inside
the disc that the scene classification calls vegetation (4) or not-vegetated (5), and
returns the median NDVI of all such pixels pooled across scenes, with the pixel count.
Clouds, shadows, water and snow are left out by the classification.

Reusable for any study that needs a before/after greenness check around a place:
crop loss near a settlement, vegetation matching of controls, placebo seasons.
Positions passed in are never written anywhere by this module.

Status (19 Dec 2026): first run on real scenes (H7a). Unreadable scenes are counted in
``failed`` rather than raising.
"""

from __future__ import annotations

import json
import math
from concurrent.futures import ThreadPoolExecutor
from datetime import date

from .http import fetch

STAC = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
TOKEN = "https://planetarycomputer.microsoft.com/api/sas/v1/token/sentinel-2-l2a"
CLEAR = (4, 5)


def token() -> str:
    return json.loads(fetch(TOKEN))["token"]


def search(lon: float, lat: float, start: date, end: date, pad_deg: float = 0.01) -> list[dict]:
    """Sentinel-2 L2A items over a small box around (lon, lat) between start and end."""
    query = {
        "collections": ["sentinel-2-l2a"],
        "bbox": [lon - pad_deg, lat - pad_deg, lon + pad_deg, lat + pad_deg],
        "datetime": f"{start.isoformat()}T00:00:00Z/{end.isoformat()}T23:59:59Z",
        "limit": 200,
    }
    found: list[dict] = []
    while True:  # a long window has more than one page; stopping at the first would drop scenes
        out = json.loads(fetch(STAC, body=json.dumps(query).encode(), headers={"Content-Type": "application/json"}))
        found += out.get("features", [])
        more = next((link for link in out.get("links", []) if link.get("rel") == "next"), None)
        if more is None or not out.get("features"):
            return found
        query = {**query, **more["body"]}


def _read(href: str, tok: str, lon: float, lat: float, radius_m: float, shape: tuple[int, int]):
    """One band's square window around the point, resampled to ``shape`` (10 m pixels)."""
    import rasterio
    from rasterio.warp import transform
    from rasterio.windows import from_bounds

    with rasterio.open(f"{href}?{tok}") as ds:
        xs, ys = transform("EPSG:4326", ds.crs, [lon], [lat])
        x, y = xs[0], ys[0]
        win = from_bounds(x - radius_m, y - radius_m, x + radius_m, y + radius_m, ds.transform)
        arr = ds.read(1, window=win, out_shape=shape, boundless=True, fill_value=0,
                      resampling=rasterio.enums.Resampling.nearest)
    return arr.astype("float64")


def scene_pixels(item: dict, tok: str, lon: float, lat: float, radius_m: float):
    """NDVI values of clear pixels inside the disc for one scene (10 m grid)."""
    import numpy as np

    n = max(1, round(2 * radius_m / 10.0))
    try:
        red = _read(item["assets"]["B04"]["href"], tok, lon, lat, radius_m, (n, n))
        nir = _read(item["assets"]["B08"]["href"], tok, lon, lat, radius_m, (n, n))
        scl = _read(item["assets"]["SCL"]["href"], tok, lon, lat, radius_m, (n, n))
    except Exception:  # noqa: BLE001 (a missing or unreadable scene is skipped and counted by the caller)
        return None
    return clear_ndvi(red, nir, scl, radius_m, offset=reflectance_offset(item))


def reflectance_offset(item: dict) -> float:
    """Digital-number offset to subtract before NDVI: 1,000 for processing baseline 04.00
    and later (scenes from 25 January 2022), 0 before. Without it, NDVI from 2021 and 2024
    scenes is not comparable."""
    raw = item.get("properties", {}).get("s2:processing_baseline")
    try:
        return 1000.0 if raw is not None and float(raw) >= 4.0 else 0.0
    except ValueError:
        return 0.0


def clear_ndvi(red, nir, scl, radius_m: float, pixel_m: float = 10.0, offset: float = 0.0):
    """NDVI of pixels inside the centred disc whose scene class is 4 or 5.

    ``offset`` is subtracted from both bands first (see ``reflectance_offset``); raw zeros
    are no-data and are dropped before that."""
    import numpy as np

    n = red.shape[0]
    yy, xx = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    inside = np.hypot(yy - c, xx - c) * pixel_m <= radius_m
    valid = (red > 0) & (nir > 0)
    red = np.clip(red - offset, 0, None)
    nir = np.clip(nir - offset, 0, None)
    ok = inside & valid & np.isin(scl, CLEAR) & (red + nir > 0)
    return ((nir - red) / (nir + red))[ok]


def median_ndvi(lon: float, lat: float, start: date, end: date, *, radius_m: float = 200.0,
                tok: str | None = None, threads: int = 8) -> dict:
    """{"ndvi": median or NaN, "pixels": n, "scenes": scenes read, "failed": scenes skipped}."""
    import numpy as np

    tok = tok or token()
    items = search(lon, lat, start, end)
    with ThreadPoolExecutor(threads) as ex:
        parts = list(ex.map(lambda it: scene_pixels(it, tok, lon, lat, radius_m), items))
    good = [p for p in parts if p is not None]
    vals = np.concatenate(good) if good else np.array([])
    return {"ndvi": float(np.median(vals)) if vals.size else math.nan, "pixels": int(vals.size),
            "scenes": len(items), "failed": len(parts) - len(good)}
