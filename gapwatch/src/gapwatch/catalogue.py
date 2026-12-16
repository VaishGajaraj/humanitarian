"""Footprints of satellite images from Microsoft Planetary Computer's public STAC.

No account is needed. Only footprints and a few properties are read; no image is
downloaded.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import date

STAC_SEARCH_URL = "https://planetarycomputer.microsoft.com/api/stac/v1/search"


@dataclass(frozen=True)
class Source:
    key: str  # short name used in the report
    collection: str
    kind: str  # "radar" or "optical"
    max_cloud: float | None = None  # optical only: scene cloud cover allowed, percent


RADAR = Source("sentinel-1", "sentinel-1-grd", "radar")
OPTICAL = Source("sentinel-2", "sentinel-2-l2a", "optical", max_cloud=30.0)
LANDSAT = Source("landsat", "landsat-c2-l2", "optical", max_cloud=30.0)
SOURCES = {source.key: source for source in (RADAR, OPTICAL, LANDSAT)}


def default_transport(url: str, body: bytes, retries: int = 3) -> bytes:
    request = urllib.request.Request(url, data=body, method="POST",
                                     headers={"Content-Type": "application/json", "User-Agent": "gapwatch"})
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=180) as response:  # noqa: S310 (fixed https host)
                return response.read()
        except (urllib.error.HTTPError, urllib.error.URLError) as error:
            if attempt == retries or (isinstance(error, urllib.error.HTTPError) and error.code < 500):
                raise
            time.sleep(2 ** attempt)
    raise AssertionError("unreachable")


def search(source: Source, bbox, start: date, end: date, *, transport=default_transport, max_pages: int = 100) -> tuple[list[dict], dict]:
    """Footprints as dicts of day, pass key, platform and geometry, plus a provenance record."""

    body: dict = {
        "collections": [source.collection],
        "bbox": [round(v, 4) for v in bbox],
        "datetime": f"{start.isoformat()}T00:00:00Z/{end.isoformat()}T23:59:59Z",
        "limit": 1000,
    }
    if source.max_cloud is not None:
        body["query"] = {"eo:cloud_cover": {"lte": source.max_cloud}}
    query_for_record = {k: v for k, v in body.items() if k not in ("bbox", "limit")}
    items: list[dict] = []
    pages = 0
    for _ in range(max_pages):
        page = json.loads(transport(STAC_SEARCH_URL, json.dumps(body).encode("utf-8")))
        pages += 1
        for feature in page.get("features", []):
            props = feature.get("properties", {})
            day = (props.get("datetime") or props.get("start_datetime") or "")[:10]
            platform = str(props.get("platform", "")).lower()
            track = props.get("sat:relative_orbit")
            items.append({
                "day": day,
                "pass": (day, platform, track) if source.kind == "radar" else (day, platform),
                "platform": platform,
                "geometry": feature["geometry"],
            })
        follow = next((link for link in page.get("links", []) if link.get("rel") == "next"), None)
        if not follow or "body" not in follow:
            break
        body = {**body, **follow["body"]}
    else:
        raise RuntimeError(f"more than {max_pages} pages for {source.collection}; shorten the window")
    record = {"catalogue": "Microsoft Planetary Computer STAC", "url": STAC_SEARCH_URL,
              "query": query_for_record, "items": len(items), "pages": pages}
    return items, record
