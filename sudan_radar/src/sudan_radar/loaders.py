"""Turn downloaded radar files into the (time, rows, cols) stacks that change.py scores.

Every scene is resampled onto one grid built around the settlement footprint, so
scenes line up pixel for pixel whatever grid they were delivered on. Two readers:

* ``read_geotiff``: Sentinel-1 RTC backscatter from ASF HyP3 (power scale, UTM), and
  HyP3 InSAR coherence GeoTIFFs. Anything rasterio can open works.
* ``read_nisar_gcov``: NISAR L2 GCOV HDF5 backscatter.
* ``read_nisar_gslc_pair``: coherence from a pair of NISAR L2 GSLC granules on the same
  track, estimated at native resolution (see coherence.py) and then resampled.

The HDF5 dataset paths follow the published NISAR product layouts as we read them
(label: unverified until a real Sudan granule has been opened). They are parameters
so they can be corrected without a code change.

rasterio and h5py are optional: ``pip install -e "./sudan_radar[raster]"``.
Footprints arrive in lon/lat (EPSG:4326) and are never written anywhere by this module.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Sequence

import numpy as np

DEFAULT_GCOV_DATASET = "/science/LSAR/GCOV/grids/frequencyA/HHHH"  # unverified on real data
DEFAULT_GSLC_DATASET = "/science/LSAR/GSLC/grids/frequencyA/HH"  # unverified on real data


@dataclass(frozen=True)
class Grid:
    """A north-up target grid: CRS, affine transform (a, b, c, d, e, f) and shape."""

    crs: str
    transform: tuple[float, float, float, float, float, float]
    shape: tuple[int, int]

    @property
    def pixel_size(self) -> float:
        return self.transform[0]


Reader = Callable[[object, Grid], np.ndarray]
"""A reader takes one manifest item (a path, or a pair of paths) and returns (rows, cols)."""


def utm_epsg(lon: float, lat: float) -> int:
    """EPSG code of the WGS 84 UTM zone containing a point."""

    if not (-180.0 <= lon <= 180.0 and -80.0 <= lat <= 84.0):
        raise ValueError("point is outside the UTM range")
    zone = min(int((lon + 180.0) // 6.0) + 1, 60)
    return (32600 if lat >= 0 else 32700) + zone


def grid_for(geometry: dict, *, pixel_size: float = 10.0, buffer_m: float = 500.0) -> Grid:
    """A UTM grid around a footprint, padded by ``buffer_m`` and snapped to the pixel size.

    The buffer gives the change map some unburned surroundings, which helps when
    reading results by eye and costs nothing in the score (the mask limits it).
    """

    from rasterio.warp import transform_geom

    if pixel_size <= 0 or buffer_m < 0:
        raise ValueError("pixel_size must be positive and buffer_m not negative")
    lon, lat = _centroid(geometry)
    crs = f"EPSG:{utm_epsg(lon, lat)}"
    projected = transform_geom("EPSG:4326", crs, geometry)
    xs, ys = zip(*_points(projected))
    left = math.floor((min(xs) - buffer_m) / pixel_size) * pixel_size
    right = math.ceil((max(xs) + buffer_m) / pixel_size) * pixel_size
    bottom = math.floor((min(ys) - buffer_m) / pixel_size) * pixel_size
    top = math.ceil((max(ys) + buffer_m) / pixel_size) * pixel_size
    shape = (int(round((top - bottom) / pixel_size)), int(round((right - left) / pixel_size)))
    return Grid(crs=crs, transform=(pixel_size, 0.0, left, 0.0, -pixel_size, top), shape=shape)


def footprint_mask(geometry: dict, grid: Grid) -> np.ndarray:
    """Boolean array on ``grid``: True for pixels whose centre lies inside the footprint."""

    from affine import Affine
    from rasterio.features import geometry_mask
    from rasterio.warp import transform_geom

    projected = transform_geom("EPSG:4326", grid.crs, geometry)
    outside = geometry_mask([projected], out_shape=grid.shape, transform=Affine(*grid.transform))
    return ~outside


def ring_mask(footprint: np.ndarray, grid: Grid, *, gap_m: float = 100.0, width_m: float = 300.0) -> np.ndarray:
    """Boolean array on ``grid``: a band of land around the footprint, for a local background.

    The band starts ``gap_m`` outside the footprint (so the village edge and nearby
    huts are left out) and is ``width_m`` wide. Distances are measured square, along
    rows and columns, which is close enough for a background sample. The default band
    fits inside the 500 m buffer that ``grid_for`` adds.
    """

    if gap_m < 0 or width_m <= 0:
        raise ValueError("gap_m must not be negative and width_m must be positive")
    inner = int(math.ceil(gap_m / grid.pixel_size))
    outer = inner + int(math.ceil(width_m / grid.pixel_size))
    return _dilate(footprint, outer) & ~_dilate(footprint, inner)


def _dilate(mask: np.ndarray, radius: int) -> np.ndarray:
    """Grow a boolean mask by ``radius`` pixels in every direction (a square neighbourhood)."""

    if radius <= 0:
        return mask.astype(bool).copy()
    size = 2 * radius + 1
    padded = np.pad(mask.astype(np.int64), radius)
    total = np.cumsum(np.cumsum(np.pad(padded, ((1, 0), (1, 0))), axis=0), axis=1)
    rows, cols = mask.shape
    window = total[size:size + rows, size:size + cols] - total[:rows, size:size + cols]
    window = window - total[size:size + rows, :cols] + total[:rows, :cols]
    return window > 0


def read_geotiff(path: Path, grid: Grid, *, band: int = 1, resampling: str = "bilinear") -> np.ndarray:
    """Resample one band of a raster onto ``grid``. No-data becomes NaN."""

    import rasterio

    with rasterio.open(path) as src:
        source = src.read(band, masked=True).astype("float32").filled(np.nan)
        return _reproject(source, src.transform, src.crs, grid, resampling)


def read_nisar_gcov(
    path: Path,
    grid: Grid,
    *,
    dataset: str = DEFAULT_GCOV_DATASET,
    resampling: str = "bilinear",
) -> np.ndarray:
    """Read one polarisation of a NISAR GCOV granule and resample it onto ``grid``.

    Reads only the block that covers the grid, since a GCOV frame is far larger than
    a village.
    """

    block, transform, crs = _read_h5_block(Path(path), grid, dataset)
    if block is None:
        return np.full(grid.shape, np.nan, dtype="float32")
    block = block.astype("float32")
    block[~np.isfinite(block)] = np.nan
    return _reproject(block, transform, crs, grid, resampling)


def read_nisar_gslc_pair(
    pair: Sequence[Path],
    grid: Grid,
    *,
    dataset: str = DEFAULT_GSLC_DATASET,
    window: int = 5,
    resampling: str = "average",
) -> np.ndarray:
    """Coherence between two GSLC granules of one track, resampled onto ``grid``.

    Coherence is estimated on the GSLC's own pixels, before any resampling, so the
    window means the same thing for every pair.
    """

    from .coherence import coherence_from_slc

    if len(pair) != 2:
        raise ValueError("a GSLC coherence item must name exactly two granules")
    (first, transform, crs), (second, transform_b, crs_b) = (
        _read_h5_block(Path(path), grid, dataset) for path in pair
    )
    if first is None or second is None:
        return np.full(grid.shape, np.nan, dtype="float32")
    if first.shape != second.shape or tuple(transform) != tuple(transform_b) or crs != crs_b:
        raise ValueError("the two GSLC granules are not on the same grid; use scenes from one track")
    gamma = coherence_from_slc(first, second, window=window)
    return _reproject(gamma, transform, crs, grid, resampling)


def build_stack(items: Sequence, grid: Grid, reader: Reader) -> np.ndarray:
    """Read each manifest item onto ``grid`` and stack them in order: (time, rows, cols).

    An item is a path, or for pair readers a list of two paths.
    """

    if not items:
        raise ValueError("a stack needs at least one scene")
    layers = []
    for item in items:
        source = tuple(Path(path) for path in item) if isinstance(item, (list, tuple)) else Path(item)
        layer = np.asarray(reader(source, grid), dtype="float32")
        if layer.shape != grid.shape:
            raise ValueError(f"{_describe(source)} came back as {layer.shape}, expected {grid.shape}")
        layers.append(layer)
    return np.stack(layers)


READERS: dict[str, Reader] = {
    "geotiff": read_geotiff,
    "nisar_gcov": read_nisar_gcov,
    "nisar_gslc_pair": read_nisar_gslc_pair,
}


def _reproject(source: np.ndarray, src_transform, src_crs, grid: Grid, resampling: str) -> np.ndarray:
    from affine import Affine
    from rasterio.warp import Resampling, reproject

    destination = np.full(grid.shape, np.nan, dtype="float32")
    reproject(
        source=source,
        destination=destination,
        src_transform=src_transform,
        src_crs=src_crs,
        src_nodata=np.nan,
        dst_transform=Affine(*grid.transform),
        dst_crs=grid.crs,
        dst_nodata=np.nan,
        resampling=Resampling[resampling],
    )
    return destination


def _read_h5_block(path: Path, grid: Grid, dataset: str):
    """The part of an HDF5 grid that covers ``grid``, with its transform and CRS.

    Coordinates are taken as pixel centres from the sibling ``xCoordinates`` and
    ``yCoordinates`` datasets and the EPSG code from the sibling ``projection``
    dataset. Returns (None, None, crs) when the granule does not reach the grid.
    """

    import h5py
    from affine import Affine
    from rasterio.crs import CRS
    from rasterio.warp import transform_bounds

    with h5py.File(path, "r") as handle:
        if dataset not in handle:
            raise KeyError(f"{dataset} not found in {path.name}; pass dataset= to match the product")
        group = handle[dataset].parent
        x = np.asarray(group["xCoordinates"][()], dtype="float64")
        y = np.asarray(group["yCoordinates"][()], dtype="float64")
        crs = CRS.from_epsg(int(group["projection"].attrs["epsg_code"]))

        left, bottom, right, top = transform_bounds(grid.crs, crs, *_grid_bounds(grid))
        dx, dy = float(x[1] - x[0]), float(y[1] - y[0])
        cols = _index_range(x, left, right, abs(dx))
        rows = _index_range(y, bottom, top, abs(dy))
        if cols is None or rows is None:
            return None, None, crs
        block = np.asarray(handle[dataset][rows[0] : rows[1], cols[0] : cols[1]])

    transform = Affine(dx, 0.0, x[cols[0]] - dx / 2.0, 0.0, dy, y[rows[0]] - dy / 2.0)
    return block, transform, crs


def _describe(source) -> str:
    if isinstance(source, tuple):
        return " + ".join(path.name for path in source)
    return source.name


def _grid_bounds(grid: Grid) -> tuple[float, float, float, float]:
    a, _, c, _, e, f = grid.transform
    rows, cols = grid.shape
    return c, f + e * rows, c + a * cols, f


def _index_range(centres: np.ndarray, low: float, high: float, step: float) -> tuple[int, int] | None:
    """Half-open index range of pixel centres within [low, high], padded by two pixels."""

    inside = np.nonzero((centres >= low - 2 * step) & (centres <= high + 2 * step))[0]
    if inside.size == 0:
        return None
    return int(inside.min()), int(inside.max()) + 1


def _points(geometry: dict) -> list[tuple[float, float]]:
    kind = geometry.get("type")
    coords = geometry.get("coordinates")
    if kind == "Polygon":
        return [tuple(point[:2]) for ring in coords for point in ring]
    if kind == "MultiPolygon":
        return [tuple(point[:2]) for polygon in coords for ring in polygon for point in ring]
    raise ValueError("footprints must be Polygon or MultiPolygon")


def _centroid(geometry: dict) -> tuple[float, float]:
    xs, ys = zip(*_points(geometry))
    return (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
