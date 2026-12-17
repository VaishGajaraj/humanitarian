"""Sign search. Names and places are made up and set in the open Atlantic; not real map data."""

import pyarrow as pa
import shapely

from geolocate.features import LocalFrame
from geolocate.search import Grid
from geolocate.signs import kept_lines, sign_search


def _tables(frame):
    def at(x, y):
        return shapely.to_wkb(shapely.Point(*frame.to_lonlat(x, y)))

    place = pa.table(
        {
            "id": ["p1", "p2"],
            "taxonomy": [None, None],
            "confidence": [0.9, 0.9],
            "names": [{"primary": "Hotel Zorbanik", "common": None, "rules": None}, {"primary": "Kafe Zorbanik", "common": None, "rules": None}],
            "geometry": [at(-300, -300), at(300, 300)],
        }
    )
    line = shapely.to_wkb(shapely.LineString([frame.to_lonlat(-500, 300), frame.to_lonlat(500, 300)]))
    segment = pa.table(
        {
            "id": ["s1"],
            "subtype": ["road"],
            "class": ["residential"],
            "names": [{"primary": "Vulytsia Tregubova", "common": None, "rules": None}],
            "geometry": [line],
        }
    )
    return {"place": place, "segment": segment}


def _grid(frame):
    lon, lat = frame.to_lonlat([-500, 500], [-500, 500])
    return Grid.over(frame, lon[0], lat[0], lon[1], lat[1], cell=50.0)


def test_kept_lines_drop_numbers_and_short_words():
    assert kept_lines(["24", "No 5", "Apteka", "ab"]) == ["Apteka"]


def test_two_signs_pick_the_spot_where_both_match():
    frame = LocalFrame(-30.0, 40.0)
    grid = _grid(frame)
    tables = _tables(frame)
    one = sign_search(tables, frame, grid, ["Zorbanik"], radius=100)
    assert one.lines_matched == 1 and one.result.n_sites == 2  # two places share the name
    both = sign_search(tables, frame, grid, ["Zorbanik", "Tregubova"], radius=100)
    assert both.top_score == 2 and both.result.n_sites == 1
    assert both.result.site_of(grid.index_of(300.0, 300.0), grid) > 0


def test_nothing_read_gives_no_sites():
    frame = LocalFrame(-30.0, 40.0)
    grid = _grid(frame)
    res = sign_search(_tables(frame), frame, grid, ["1234", "Nowhere Unknown"], radius=100)
    assert res.lines_kept == 1 and res.lines_matched == 0 and res.result.n_sites == 0
