"""Unit tests. Geometries here are hand-placed in the open Atlantic to check the code; not real map data."""

import numpy as np
import pyarrow as pa
import shapely

from geolocate.features import PHYSICAL, SIGNED, LocalFrame, kind_geometries
from geolocate.search import Grid, kinds_near, near_masks, search, site_table


def frame_and_grid():
    frame = LocalFrame(-30.0, 40.0)
    # a 1 km x 1 km box around the frame origin
    lon, lat = frame.to_lonlat([-500, 500], [-500, 500])
    grid = Grid.over(frame, lon[0], lat[0], lon[1], lat[1], cell=50.0)
    return frame, grid


def test_frame_round_trip():
    frame = LocalFrame(-30.0, 40.0)
    x, y = frame.to_xy(-29.99, 40.01)
    lon, lat = frame.to_lonlat(x, y)
    assert abs(lon + 29.99) < 1e-9 and abs(lat - 40.01) < 1e-9
    assert 845 < x < 860 and 1100 < y < 1110  # ~0.01 deg east and north


def test_two_clues_one_site():
    frame, grid = frame_and_grid()
    geoms = {
        "railway": np.array([shapely.LineString([(-500, 0), (500, 0)])]),
        "bridge": np.array([shapely.Point(200, 10), shapely.Point(-300, 400)]),
    }
    masks = near_masks(geoms, grid, radius=60)
    rail_only = search(masks, ["railway"], grid)
    both = search(masks, ["railway", "bridge"], grid)
    assert rail_only.n_sites == 1  # one long strip
    assert both.n_sites == 1  # only the bridge on the railway
    assert both.n_cells < rail_only.n_cells
    sites = site_table(both, grid, frame)
    x, y = frame.to_xy(sites[0]["lon"], sites[0]["lat"])
    assert abs(x - 200) < 60 and abs(y) < 60


def test_missing_kind_gives_no_sites():
    frame, grid = frame_and_grid()
    geoms = {"railway": np.array([shapely.LineString([(-500, 0), (500, 0)])]), "tram": np.array([], dtype=object)}
    masks = near_masks(geoms, grid, radius=100)
    assert search(masks, ["railway", "tram"], grid).n_sites == 0


def test_truth_cell_inside_search_when_radius_has_margin():
    frame, grid = frame_and_grid()
    geoms = {"bridge": np.array([shapely.Point(123, -77)])}
    truth = (180.0, -10.0)  # 88 m from the bridge
    assert kinds_near(geoms, *truth, radius=100) == {"bridge"}
    masks = near_masks(geoms, grid, radius=100 + grid.cell / np.sqrt(2))
    res = search(masks, ["bridge"], grid)
    assert res.site_of(grid.index_of(*truth), grid) > 0


def test_kind_rules_and_place_confidence():
    frame = LocalFrame(-30.0, 40.0)
    wkb = lambda g: shapely.to_wkb(g)
    place = pa.table(
        {
            "id": ["a", "b"],
            "taxonomy": [
                {"primary": "gas_station", "hierarchy": ["travel", "gas_station"], "alternates": None},
                {"primary": "gas_station", "hierarchy": ["travel", "gas_station"], "alternates": None},
            ],
            "confidence": [0.9, 0.2],
            "geometry": [wkb(shapely.Point(-30.0, 40.0)), wkb(shapely.Point(-29.999, 40.0))],
        }
    )
    water = pa.table(
        {
            "id": ["w", "p"],
            "subtype": ["river", "human_made"],
            "class": ["river", "swimming_pool"],
            "geometry": [wkb(shapely.LineString([(-30, 40), (-29.99, 40)])), wkb(shapely.Point(-30, 40))],
        }
    )
    kinds = {"fuel_station": SIGNED["fuel_station"], "water_body": PHYSICAL["water_body"]}
    out = kind_geometries({"place": place, "water": water}, frame, kinds)
    assert len(out["fuel_station"]) == 1  # low-confidence place dropped
    assert len(out["water_body"]) == 1  # swimming pool is not a water body
