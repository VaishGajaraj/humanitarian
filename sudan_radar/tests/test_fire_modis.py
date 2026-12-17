import importlib.util
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("fire_modis", ROOT / "scripts" / "fire_modis.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_tile_centre_lands_mid_tile_and_a_disc_has_the_right_area():
    fm = _load()
    lon, lat = fm.tile_centre(20, 7)
    pixels = fm.tile_pixels(lon, lat, 1.0)
    assert list(pixels) == [(20, 7)]
    rows = [r for r, _ in pixels[(20, 7)]]
    cols = [c for _, c in pixels[(20, 7)]]
    assert 595 <= min(rows) and max(rows) <= 605 and 595 <= min(cols) and max(cols) <= 605
    # The fire mask has 1200 cells a tile, about 927 m each: a 1 km disc holds about
    # pi / 0.927**2 = 3.7 cell centres, a 2 km disc about 14.6.
    assert abs(fm.PIX_M - 926.6) < 1
    assert 3 <= len(pixels[(20, 7)]) <= 5
    assert 11 <= len(fm.tile_pixels(lon, lat, 2.0)[(20, 7)]) <= 18


def test_a_disc_on_a_tile_edge_splits_between_tiles():
    fm = _load()
    lon, lat = fm.tile_centre(20, 7)
    x, y = fm.sinusoidal(lon, lat)
    edge_x = fm.X0 + 21 * fm.TILE_M  # the boundary between h20 and h21
    edge_lon = math.degrees(edge_x / (fm.R_SIN * math.cos(math.radians(lat))))
    tiles = fm.tile_pixels(edge_lon, lat, 1.0)
    assert set(tiles) == {(20, 7), (21, 7)}


def test_counts_from_mask_counts_every_class():
    fm = _load()
    mask = np.array([[4, 4, 5], [7, 9, 0]], dtype=np.uint8)
    assert fm.counts_from_mask(mask) == [1, 0, 0, 0, 2, 1, 0, 1, 0, 1]
