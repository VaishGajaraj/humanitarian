"""Turn downloaded radar files into the (time, rows, cols) stacks that change.py scores.

Every scene is resampled onto one grid built around the settlement footprint, so
scenes line up pixel for pixel whatever grid they were delivered on. Two readers:

* ``read_geotiff``: Sentinel-1 RTC backscatter from ASF HyP3 (power scale, UTM), and
  HyP3 InSAR coherence GeoTIFFs. Anything rasterio can open works.
* ``read_nisar_gcov``: NISAR L2 GCOV HDF5 backscatter.
* ``read_nisar_gslc_pair``: coherence from a pair of NISAR L2 GSLC granules on the same
  track, estimated at native resolution and then resampled.

The two NISAR readers are thin wrappers: reading the HDF5 and estimating coherence
is done by ``understory_core.l2_products`` in the Understory repo, which owns NISAR
code. They only ask it for the window around the grid and resample the result. The
product layouts are as read from NISAR's documents (label: unverified until a real
Sudan granule has been opened).

rasterio is optional: ``pip install -e "./sudan_radar[raster]"``. The NISAR readers
also need ``pip install -e "./sudan_radar[nisar]"``.
Footprints arrive in lon/lat (EPSG:4326) and are never written anywhere by this module.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Sequence

import numpy as np

NISAR_PAD_M = 100.0
"""Extra margin read around the grid, so coherence windows and resampling have real
pixels at the grid's edge. Used for GeoTIFF windows too."""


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
    from rasterio.warp import transform_bounds
    from rasterio.windows import Window, from_bounds

    with rasterio.open(path) as src:
        # Read only the part that covers the grid: remote scenes are whole swaths.
        left, bottom, right, top = transform_bounds(grid.crs, src.crs, *_grid_bounds(grid, pad=NISAR_PAD_M))
        raw = from_bounds(left, bottom, right, top, src.transform)
        col0, row0 = max(math.floor(raw.col_off), 0), max(math.floor(raw.row_off), 0)
        col1 = min(math.ceil(raw.col_off + raw.width), src.width)
        row1 = min(math.ceil(raw.row_off + raw.height), src.height)
        if col1 <= col0 or row1 <= row0:
            return np.full(grid.shape, np.nan, dtype="float32")
        window = Window(col0, row0, col1 - col0, row1 - row0)
        source = src.read(band, window=window, masked=True).astype("float32").filled(np.nan)
        return _reproject(source, src.window_transform(window), src.crs, grid, resampling)


def read_nisar_gcov(
    path: Path,
    grid: Grid,
    *,
    polarization: str = "HHHH",
    frequency: str = "frequencyA",
    resampling: str = "bilinear",
) -> np.ndarray:
    """One polarisation of a NISAR GCOV granule, resampled onto ``grid``.

    Reads only the window that covers the grid. All NaN if the granule misses it.
    """

    from understory_core.l2_products import BoundsOutsideGranuleError, extract_gcov_backscatter

    try:
        layer = extract_gcov_backscatter(
            path,
            polarization=polarization,
            frequency=frequency,
            bounds=_grid_bounds(grid, pad=NISAR_PAD_M),
            bounds_crs=grid.crs,
        )
    except BoundsOutsideGranuleError:
        return np.full(grid.shape, np.nan, dtype="float32")
    return _reproject_layer(layer, grid, resampling)


def read_nisar_gslc_pair(
    pair: Sequence[Path],
    grid: Grid,
    *,
    polarization: str = "HH",
    frequency: str = "frequencyA",
    window: int = 5,
    resampling: str = "average",
) -> np.ndarray:
    """Coherence between two GSLC granules of one track, resampled onto ``grid``.

    Coherence is estimated on the GSLC's own pixels, before any resampling, so the
    window means the same thing for every pair.
    """

    from understory_core.l2_products import BoundsOutsideGranuleError, extract_gslc_coherence

    if len(pair) != 2:
        raise ValueError("a GSLC coherence item must name exactly two granules")
    try:
        gamma = extract_gslc_coherence(
            pair[0],
            pair[1],
            window=window,
            polarization=polarization,
            frequency=frequency,
            bounds=_grid_bounds(grid, pad=NISAR_PAD_M),
            bounds_crs=grid.crs,
        )
    except BoundsOutsideGranuleError:
        return np.full(grid.shape, np.nan, dtype="float32")
    return _reproject_layer(gamma, grid, resampling)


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


def _reproject_layer(layer, grid: Grid, resampling: str) -> np.ndarray:
    """Resample an xarray layer with pixel-centre x/y coordinates and a ``crs`` attribute."""

    from affine import Affine

    x = np.asarray(layer["x"], dtype="float64")
    y = np.asarray(layer["y"], dtype="float64")
    if x.size < 2 or y.size < 2:
        raise ValueError("the granule window is under two pixels across; cannot place it")
    dx, dy = float(x[1] - x[0]), float(y[1] - y[0])
    transform = Affine(dx, 0.0, x[0] - dx / 2.0, 0.0, dy, y[0] - dy / 2.0)
    values = np.asarray(layer.values, dtype="float32")
    return _reproject(values, transform, layer.attrs["crs"], grid, resampling)


def _describe(source) -> str:
    if isinstance(source, tuple):
        return " + ".join(path.name for path in source)
    return source.name


def _grid_bounds(grid: Grid, *, pad: float = 0.0) -> tuple[float, float, float, float]:
    a, _, c, _, e, f = grid.transform
    rows, cols = grid.shape
    return c - pad, f + e * rows - pad, c + a * cols + pad, f + pad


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
