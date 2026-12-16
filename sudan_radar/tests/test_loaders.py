"""Loader tests. The footprint is a made-up square in the open Atlantic, far from anyone."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

from sudan_radar.loaders import Grid, build_stack, utm_epsg

# A synthetic footprint about 220 m on a side, in open ocean.
SQUARE = {
    "type": "Polygon",
    "coordinates": [[[-33.001, -0.001], [-32.999, -0.001], [-32.999, 0.001], [-33.001, 0.001], [-33.001, -0.001]]],
}


def test_utm_epsg_zones():
    assert utm_epsg(-33.0, 0.0) == 32625
    assert utm_epsg(-33.0, -0.5) == 32725
    assert utm_epsg(-30.0, 0.0) == 32626  # zone 26 starts at 30 degrees west
    assert utm_epsg(180.0, 10.0) == 32660
    with pytest.raises(ValueError):
        utm_epsg(0.0, 85.0)


def test_build_stack_orders_and_checks_shape():
    grid = Grid(crs="EPSG:32625", transform=(10.0, 0.0, 0.0, 0.0, -10.0, 0.0), shape=(3, 4))
    values = {"a.tif": 1.0, "b.tif": 2.0}
    stack = build_stack([Path("a.tif"), Path("b.tif")], grid, lambda path, g: np.full(g.shape, values[path.name]))
    assert stack.shape == (2, 3, 4)
    assert stack[0, 0, 0] == 1.0 and stack[1, 0, 0] == 2.0
    with pytest.raises(ValueError):
        build_stack([Path("a.tif")], grid, lambda path, g: np.zeros((2, 2)))
    with pytest.raises(ValueError):
        build_stack([], grid, lambda path, g: np.zeros(g.shape))


def test_build_stack_passes_pairs_as_tuples():
    grid = Grid(crs="EPSG:32625", transform=(10.0, 0.0, 0.0, 0.0, -10.0, 0.0), shape=(2, 2))
    seen = []
    build_stack([["a.h5", "b.h5"]], grid, lambda item, g: seen.append(item) or np.zeros(g.shape))
    assert seen == [(Path("a.h5"), Path("b.h5"))]


rasterio = pytest.importorskip("rasterio")


def test_grid_for_snaps_and_pads():
    from sudan_radar.loaders import grid_for

    grid = grid_for(SQUARE, pixel_size=10.0, buffer_m=100.0)
    assert grid.crs == "EPSG:32625"
    a, _, left, _, e, top = grid.transform
    assert a == 10.0 and e == -10.0
    assert left % 10.0 == 0 and top % 10.0 == 0
    rows, cols = grid.shape
    assert 40 <= rows <= 46 and 40 <= cols <= 46  # about 220 m plus 2 x 100 m


def test_footprint_mask_area():
    from sudan_radar.loaders import footprint_mask, grid_for

    grid = grid_for(SQUARE, pixel_size=10.0, buffer_m=100.0)
    mask = footprint_mask(SQUARE, grid)
    assert mask.dtype == bool and mask.shape == grid.shape
    assert 440 <= mask.sum() <= 520  # about 222 m x 221 m at 10 m pixels
    assert not mask[0].any() and not mask[-1].any()


def _write_geotiff(path, grid, value, pixel=20.0, nodata_rows=0):
    from affine import Affine

    a, _, left, _, e, top = grid.transform
    rows = int(grid.shape[0] * abs(e) / pixel) + 4
    cols = int(grid.shape[1] * a / pixel) + 4
    data = np.full((rows, cols), value, dtype="float32")
    data[:nodata_rows] = -9999.0
    transform = Affine(pixel, 0, left - 2 * pixel, 0, -pixel, top + 2 * pixel)
    with rasterio.open(
        path, "w", driver="GTiff", height=rows, width=cols, count=1, dtype="float32",
        crs=grid.crs, transform=transform, nodata=-9999.0,
    ) as dst:
        dst.write(data, 1)


def test_read_geotiff_resamples_and_masks_nodata(tmp_path):
    from sudan_radar.loaders import grid_for, read_geotiff

    grid = grid_for(SQUARE, pixel_size=10.0, buffer_m=100.0)
    path = tmp_path / "rtc.tif"
    _write_geotiff(path, grid, 0.5, nodata_rows=6)
    layer = read_geotiff(path, grid)
    assert layer.shape == grid.shape
    assert np.isnan(layer[0, 5])
    middle = layer[grid.shape[0] // 2]
    assert np.allclose(middle[np.isfinite(middle)], 0.5)
    assert np.isfinite(middle).all()


h5py = pytest.importorskip("h5py")
nisar = pytest.mark.skipif(
    importlib.util.find_spec("understory_core") is None, reason="needs the nisar extra"
)


def _write_gcov(path, grid, value, pixel=20.0, offset=0.0, product="GCOV", name="HHHH"):
    a, _, left, _, e, top = grid.transform
    x = np.arange(left - 200.0, left + a * grid.shape[1] + 200.0, pixel) + offset
    y = np.arange(top + 200.0, top + e * grid.shape[0] - 200.0, -pixel)
    data = value(y.size, x.size) if callable(value) else np.full((y.size, x.size), value, dtype="float32")
    with h5py.File(path, "w") as handle:
        freq = handle.create_group(f"science/LSAR/{product}/grids/frequencyA")
        freq[name] = data
        freq["xCoordinates"] = x
        freq["yCoordinates"] = y
        freq["projection"] = np.int32(0)
        freq["projection"].attrs["epsg_code"] = int(grid.crs.split(":")[1])


@nisar
def test_read_nisar_gcov_reads_the_block(tmp_path):
    from sudan_radar.loaders import grid_for, read_nisar_gcov

    grid = grid_for(SQUARE, pixel_size=10.0, buffer_m=100.0)
    path = tmp_path / "gcov.h5"
    _write_gcov(path, grid, 0.2)
    layer = read_nisar_gcov(path, grid)
    assert layer.shape == grid.shape
    assert np.allclose(layer, 0.2)


@nisar
def test_read_nisar_gcov_errors_and_gaps(tmp_path):
    from sudan_radar.loaders import grid_for, read_nisar_gcov

    grid = grid_for(SQUARE, pixel_size=10.0, buffer_m=100.0)
    path = tmp_path / "gcov.h5"
    _write_gcov(path, grid, 0.2)
    with pytest.raises(KeyError):
        read_nisar_gcov(path, grid, polarization="HVHV")

    far = tmp_path / "far.h5"
    _write_gcov(far, grid, 0.2, offset=1_000_000.0)
    assert np.isnan(read_nisar_gcov(far, grid)).all()


@nisar
def test_read_nisar_gslc_pair_estimates_coherence_on_native_pixels(tmp_path):
    from sudan_radar.loaders import grid_for, read_nisar_gslc_pair

    grid = grid_for(SQUARE, pixel_size=10.0, buffer_m=100.0)
    rng = np.random.default_rng(3)
    speckle = {}

    def image(key):
        def make(rows, cols):
            if key not in speckle:
                speckle[key] = (rng.normal(size=(rows, cols)) + 1j * rng.normal(size=(rows, cols))).astype("complex64")
            return speckle[key]
        return make

    paths = {}
    for name, key in (("a", "same"), ("b", "same"), ("c", "other")):
        paths[name] = tmp_path / f"{name}.h5"
        _write_gcov(paths[name], grid, image(key), pixel=5.0, product="GSLC", name="HH")

    stable = read_nisar_gslc_pair((paths["a"], paths["b"]), grid)
    changed = read_nisar_gslc_pair((paths["a"], paths["c"]), grid)
    assert stable.shape == grid.shape
    assert np.nanmean(stable) > 0.99
    assert np.nanmean(changed) < 0.3

    shifted = tmp_path / "shifted.h5"
    _write_gcov(shifted, grid, image("same"), pixel=5.0, offset=2.5, product="GSLC", name="HH")
    with pytest.raises(ValueError):
        read_nisar_gslc_pair((paths["a"], shifted), grid)
    with pytest.raises(ValueError):
        read_nisar_gslc_pair((paths["a"],), grid)


def test_ring_mask_leaves_a_gap_and_stays_outside_the_footprint():
    from sudan_radar.loaders import footprint_mask, grid_for, ring_mask

    grid = grid_for(SQUARE)
    footprint = footprint_mask(SQUARE, grid)
    ring = ring_mask(footprint, grid, gap_m=100.0, width_m=300.0)

    assert ring.any()
    assert not (ring & footprint).any()
    rows, cols = np.nonzero(footprint)
    ring_rows, ring_cols = np.nonzero(ring)
    # Square distance from the footprint's box to the nearest ring pixel is the gap.
    nearest = min(
        max(max(rows.min() - r, r - rows.max(), 0), max(cols.min() - c, c - cols.max(), 0))
        for r, c in zip(ring_rows, ring_cols)
    )
    assert nearest == 11  # 100 m gap at 10 m pixels, then the band starts
    with pytest.raises(ValueError):
        ring_mask(footprint, grid, width_m=0.0)


def test_read_geotiff_reads_only_what_covers_the_grid(tmp_path):
    from sudan_radar.loaders import grid_for, read_geotiff

    grid = grid_for(SQUARE, pixel_size=10.0, buffer_m=100.0)
    near = tmp_path / "near.tif"
    _write_geotiff(near, grid, 0.5)
    assert np.allclose(read_geotiff(near, grid), 0.5)

    far = tmp_path / "far.tif"
    shifted = Grid(grid.crs, (*grid.transform[:2], grid.transform[2] + 50_000.0, *grid.transform[3:]), grid.shape)
    _write_geotiff(far, shifted, 0.5)
    assert np.isnan(read_geotiff(far, grid)).all()
