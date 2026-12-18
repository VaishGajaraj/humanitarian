import gzip
import io

from hcommon.buildings import area_near, rows_from

# Made-up rows for the test only: two buildings near point a, one low-confidence, one far.
CSV = (
    "latitude,longitude,area_in_meters,confidence,geometry,full_plus_code\n"
    "10.0,20.0,50.0,0.9,POLY,X\n"
    "10.001,20.0,30.0,0.8,POLY,X\n"
    "10.0,20.001,99.0,0.5,POLY,X\n"
    "10.01,20.0,70.0,0.9,POLY,X\n"
)


def test_area_near_counts_only_close_confident_buildings():
    stream = io.BytesIO(gzip.compress(CSV.encode()))
    out = area_near({"a": (20.0, 10.0), "b": (21.0, 11.0)}, rows_from(stream), radius_m=200, min_confidence=0.7)
    assert out["a"] == {"area_m2": 80.0, "buildings": 2}
    assert out["b"] == {"area_m2": 0.0, "buildings": 0}


def test_radius_edge():
    stream = io.BytesIO(gzip.compress(CSV.encode()))
    # 0.001 degrees of latitude is about 111 m: inside 150 m, outside 100 m
    assert area_near({"a": (20.0, 10.0)}, rows_from(stream), radius_m=100)["a"]["buildings"] == 1
