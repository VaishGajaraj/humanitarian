from datetime import date

import pytest

from hcommon import grid, periods, safety


def test_quarters_and_keys():
    assert periods.quarter_of("2023-05-02") == 2
    assert periods.quarter_of(date(2023, 12, 31)) == 4
    assert periods.quarter_bounds(2024, 1) == (date(2024, 1, 1), date(2024, 3, 31))
    assert periods.parse_quarter_key("2022 Q1") == (2022, 1)
    assert periods.parse_quarter_key("2022Q1") == (2022, 1)


def test_season_named_by_last_month():
    months = periods.season_months(2014, (11, 12, 1, 2, 3, 4))
    assert months[0] == (2013, 11) and months[-1] == (2014, 4) and len(months) == 6
    assert periods.season_months(2010, (6, 7, 8, 9)) == [(2010, 6), (2010, 7), (2010, 8), (2010, 9)]


def test_cells_fold_and_round_trip():
    assert grid.cell_index(-0.1, 0.1, 0.25) == (-1, 0)
    assert grid.cell_index(190.0, 0.0, 0.25)[0] == grid.cell_index(-170.0, 0.0, 0.25)[0]
    west, south, east, north = grid.cell_bounds(-1, 0, 0.25)
    assert (west, south, east, north) == (-0.25, 0.0, 0.0, 0.25)
    assert grid.cell_area_km2(0, 0.25) > grid.cell_area_km2(300, 0.25) > 0


def test_cells_with_centre_in():
    from shapely.geometry import box

    assert sorted(grid.cells_with_centre_in(box(0, 0, 0.5, 0.26), 0.25)) == [(0, 0), (1, 0)]


def test_safety_rejects_shapes_and_coordinates():
    safety.assert_no_shapes([{"country": "SDN", "cells": 3}])
    with pytest.raises(ValueError):
        safety.assert_no_shapes([{"geometry": "x"}])
    with pytest.raises(ValueError):
        safety.assert_no_coordinates_in_text("seen at 13.452, 22.318 last week")
    safety.assert_no_coordinates_in_text("2022 Q1 to 2025 Q1, 28% dark")
