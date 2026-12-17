"""Read Overture Maps layers for one bounding box, straight from its open S3 bucket.

Overture's release files are GeoParquet with a `bbox` struct per row, so a filter on
those four numbers lets pyarrow skip almost every row group. No account is needed.
Each area is cached as local Parquet so repeat runs do not re-download it.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

RELEASE = "2026-12-16.0"
BUCKET = "overturemaps-us-west-2"
# Bumped whenever LAYERS keeps different columns, so an old cache is not reused.
CACHE_SCHEMA = "v2"

# (theme, type, columns kept besides geometry and bbox)
LAYERS: dict[str, tuple[str, str, list[str]]] = {
    "place": ("places", "place", ["id", "taxonomy", "confidence", "names"]),
    "segment": ("transportation", "segment", ["id", "subtype", "class", "names"]),
    "water": ("base", "water", ["id", "subtype", "class"]),
    "infrastructure": ("base", "infrastructure", ["id", "subtype", "class"]),
    "land_use": ("base", "land_use", ["id", "subtype", "class"]),
}


@dataclass(frozen=True)
class BBox:
    """west, south, east, north in degrees."""

    west: float
    south: float
    east: float
    north: float

    def key(self) -> str:
        return f"{self.west:.4f}_{self.south:.4f}_{self.east:.4f}_{self.north:.4f}"

    @property
    def centre(self) -> tuple[float, float]:
        return ((self.west + self.east) / 2, (self.south + self.north) / 2)


def _filesystem():
    import pyarrow.fs as pafs

    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    kwargs = {"anonymous": True, "region": "us-west-2"}
    if proxy:
        kwargs["proxy_options"] = proxy
    return pafs.S3FileSystem(**kwargs)


def read_layer(name: str, bbox: BBox, release: str = RELEASE):
    """All rows of one layer whose own bbox touches `bbox`, as a pyarrow Table."""
    import pyarrow.compute as pc
    import pyarrow.dataset as ds

    theme, typ, cols = LAYERS[name]
    path = f"{BUCKET}/release/{release}/theme={theme}/type={typ}/"
    dataset = ds.dataset(path, filesystem=_filesystem(), format="parquet")
    touch = (
        (pc.field("bbox", "xmax") >= bbox.west)
        & (pc.field("bbox", "xmin") <= bbox.east)
        & (pc.field("bbox", "ymax") >= bbox.south)
        & (pc.field("bbox", "ymin") <= bbox.north)
    )
    return dataset.to_table(columns=cols + ["geometry"], filter=touch)


def fetch_area(bbox: BBox, cache_dir: Path, release: str = RELEASE) -> dict:
    """Every layer for `bbox`, read from the cache when present."""
    import pyarrow.parquet as pq

    folder = Path(cache_dir) / release / CACHE_SCHEMA / bbox.key()
    folder.mkdir(parents=True, exist_ok=True)
    out = {}
    for name in LAYERS:
        file = folder / f"{name}.parquet"
        if file.exists():
            out[name] = pq.read_table(file)
        else:
            table = read_layer(name, bbox, release)
            pq.write_table(table, file)
            out[name] = table
    return out
