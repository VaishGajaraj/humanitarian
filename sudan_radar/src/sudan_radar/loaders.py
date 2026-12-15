"""Turn downloaded radar files into the (time, rows, cols) stacks that change.py scores.

Every scene is resampled onto one grid built around the settlement footprint, so
scenes line up pixel for pixel whatever grid they were delivered on. Two readers:

* ``read_geotiff``: Sentinel-1 RTC backscatter from ASF HyP3 (power scale, UTM), and
  HyP3 InSAR coherence GeoTIFFs. Anything rasterio can open works.
* ``read_nisar_gcov``: NISAR L2 GCOV HDF5 backscatter. The internal dataset path
  follows the published GCOV product layout as we read it (label: unverified until a
  real Sudan granule has been opened). It is a parameter so it can be corrected
  without a code change.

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


@dataclass(frozen=True)
class Grid:
    """A north-up target grid: CRS, affine transform (a, b, c, d, e, f) and shape."""

    crs: str
    transform: tuple[float, float, float, float, float, float]
    shape: tuple[int, int]

    @property
    def pixel_size(self) -> float:
        return self.transform[0]


Reader = Callable[[Path, Grid], np.ndarray]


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
    a village. Coordinates are taken as pixel centres from the sibling
    ``xCoordinates``/``yCoordinates`` datasets and the EPSG code from the sibling
    ``projection`` dataset.
    """

    import h5py
    from affine import Affine
    from rasterio.crs import CRS
    from rasterio.warp import transform_bounds

    with h5py.File(path, "r") as handle:
        if dataset not in handle:
            raise KeyError(f"{dataset} not found in {Path(path).name}; pass dataset= to match the product")
        group = handle[dataset].parent
        x = np.asarray(group["xCoordinates"][()], dtype="float64")
        y = np.asarray(group["yCoordinates"][()], dtype="float64")
        epsg = int(group["projection"].attrs["epsg_code"])
        src_crs = CRS.from_epsg(epsg)

        left, bottom, right, top = transform_bounds(grid.crs, src_crs, *_grid_bounds(grid))
        dx, dy = float(x[1] - x[0]), float(y[1] - y[0])
        cols = _index_range(x, left, right, abs(dx))
        rows = _index_range(y, bottom, top, abs(dy))
        if cols is None or rows is None:
            return np.full(grid.shape, np.nan, dtype="float32")
        block = np.asarray(handle[dataset][rows[0] : rows[1], cols[0] : cols[1]], dtype="float32")

    block[~np.isfinite(block)] = np.nan
    transform = Affine(dx, 0.0, x[cols[0]] - dx / 2.0, 0.0, dy, y[rows[0]] - dy / 2.0)
    return _reproject(block, transform, src_crs, grid, resampling)


def build_stack(paths: Sequence[Path], grid: Grid, reader: Reader) -> np.ndarray:
    """Read each scene onto ``grid`` and stack them in the given order: (time, rows, cols)."""

    if not paths:
        raise ValueError("a stack needs at least one scene")
    layers = []
    for path in paths:
        layer = np.asarray(reader(Path(path), grid), dtype="float32")
        if layer.shape != grid.shape:
            raise ValueError(f"{Path(path).name} came back as {layer.shape}, expected {grid.shape}")
        layers.append(layer)
    return np.stack(layers)


READERS: dict[str, Reader] = {"geotiff": read_geotiff, "nisar_gcov": read_nisar_gcov}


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
