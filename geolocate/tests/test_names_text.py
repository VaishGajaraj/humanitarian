"""Unit tests for name matching, caption parsing, partial matching and OpenMap.

Places and names here are made up and hand-placed in the open Atlantic to check the
code; they are not real map data.
"""

import numpy as np
import pyarrow as pa
import shapely

from geolocate import OpenMap, name_matches, parse
from geolocate.overture import BBox
from geolocate.search import Grid, near_masks, search
from geolocate.features import LocalFrame


def test_names_across_scripts_and_spellings():
    assert name_matches("Epicenter", "Епіцентр")
    assert name_matches("Nikolsky Mall", "ТРЦ «Нікольський»")
    assert name_matches("Gorky Park", "Парк Горького")
    assert name_matches("Heroiv Pratsi St", "вулиця Героїв Праці")
    assert not name_matches("Intersport", "Епіцентр")


def test_numbers_must_match_exactly():
    assert name_matches("School No. 42", "Школа 42")
    assert not name_matches("School No. 42", "Школа 142")


def test_parse_kinds_and_names():
    c = parse("Damage at the Ozerna Mall and a school after strike in Kharkiv")
    assert "shopping_mall" in c.kinds and "school" in c.kinds
    assert ("Ozerna mall", "shopping_mall") in c.names
    assert not any("Kharkiv" in n for n, _ in c.names)  # city names are not places


def test_parse_numbered_school_and_areas():
    c = parse("Damaged kindergarten number 323 in Ozerna district")
    assert ("323", "school") in c.names
    assert not any("Ozerna" in n for n, _ in c.names)  # a district is an area, not a place
    assert not parse("Car parked near the parking lot").kinds  # "park" inside parking


def test_min_match_allows_one_missing_clue():
    frame = LocalFrame(-30.0, 40.0)
    lon, lat = frame.to_lonlat([-500, 500], [-500, 500])
    grid = Grid.over(frame, lon[0], lat[0], lon[1], lat[1], cell=50.0)
    geoms = {
        "a": np.array([shapely.Point(0, 0)]),
        "b": np.array([shapely.Point(10, 0)]),
        "c": np.array([shapely.Point(400, 400)]),  # the third clue is somewhere else
    }
    masks = near_masks(geoms, grid, radius=60)
    assert search(masks, ["a", "b", "c"], grid).n_sites == 0
    assert search(masks, ["a", "b", "c"], grid, min_match=2).n_sites == 1


def _toy_map() -> OpenMap:
    bbox = BBox(-30.01, 39.99, -29.99, 40.01)
    place = pa.table({
        "id": ["p1", "p2", "p3"],
        "taxonomy": [{"primary": "school", "hierarchy": ["education", "school"]},
                     {"primary": "school", "hierarchy": ["education", "school"]},
                     {"primary": "post_office", "hierarchy": ["post_office"]}],
        "confidence": [0.9, 0.9, 0.9],
        "names": [{"primary": "Школа 42", "common": None, "rules": None},
                  {"primary": "Школа 142", "common": None, "rules": None},
                  {"primary": "Нова Пошта 42", "common": None, "rules": None}],
        "geometry": shapely.to_wkb(shapely.points([(-30.0, 40.0), (-29.995, 40.005), (-29.999, 40.0)])),
    })
    return OpenMap(bbox, {"place": place})


def test_openmap_distance_and_numbered_name():
    m = _toy_map()
    assert m.distance(-30.0, 40.0, "school") < 1
    assert m.distance(-30.0, 40.0, "post_office") < 100
    assert np.isnan(m.distance(-30.0, 40.0, "tram"))
    sites = m.search(names=["School No. 42"], radius=60)
    assert len(sites) == 1  # school 42 only, not school 142 or the post office numbered 42
    assert abs(sites[0]["lon"] + 30.0) < 0.001
    assert m.kinds_near(-30.0, 40.0, 150, ["school", "post_office", "tram"]) == {"school", "post_office"}


def test_distance_and_geometries_find_a_numbered_school():
    # `geolocate check --name "School No. 42"` goes through distance(); it used to say
    # "not on the map here" for every numbered name, because the kind was not passed on.
    m = _toy_map()
    assert m.distance(-30.0, 40.0, name="School No. 42") < 1
    assert len(m.geometries(name="School No. 42")) == 1
    assert np.isnan(m.distance(-30.0, 40.0, name="School No. 7"))
