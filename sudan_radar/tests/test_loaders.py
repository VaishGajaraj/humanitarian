"""Loader tests. The footprint is a made-up square in the open Atlantic, far from anyone."""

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


def _write_gcov(path, grid, value, pixel=20.0, offset=0.0):
    a, _, left, _, e, top = grid.transform
    x = np.arange(left - 200.0, left + a * grid.shape[1] + 200.0, pixel) + offset
    y = np.arange(top + 200.0, top + e * grid.shape[0] - 200.0, -pixel)
    with h5py.File(path, "w") as handle:
        freq = handle.create_group("science/LSAR/GCOV/grids/frequencyA")
        freq["HHHH"] = np.full((y.size, x.size), value, dtype="float32")
        freq["xCoordinates"] = x
        freq["yCoordinates"] = y
        freq["projection"] = np.int32(0)
        freq["projection"].attrs["epsg_code"] = int(grid.crs.split(":")[1])


def test_read_nisar_gcov_reads_the_block(tmp_path):
    from sudan_radar.loaders import grid_for, read_nisar_gcov

    grid = grid_for(SQUARE, pixel_size=10.0, buffer_m=100.0)
    path = tmp_path / "gcov.h5"
    _write_gcov(path, grid, 0.2)
    layer = read_nisar_gcov(path, grid)
    assert layer.shape == grid.shape
    assert np.allclose(layer, 0.2)


def test_read_nisar_gcov_errors_and_gaps(tmp_path):
    from sudan_radar.loaders import grid_for, read_nisar_gcov

    grid = grid_for(SQUARE, pixel_size=10.0, buffer_m=100.0)
    path = tmp_path / "gcov.h5"
    _write_gcov(path, grid, 0.2)
    with pytest.raises(KeyError):
        read_nisar_gcov(path, grid, dataset="/science/LSAR/GCOV/grids/frequencyA/HVHV")

    far = tmp_path / "far.h5"
    _write_gcov(far, grid, 0.2, offset=1_000_000.0)
    assert np.isnan(read_nisar_gcov(far, grid)).all()
