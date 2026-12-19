"""grouped_search_boxes: few boxes for many-part outlines, none across the date line."""

from shapely.geometry import MultiPolygon, box

from hcommon.grid import grouped_search_boxes, search_boxes


def test_many_islands_on_one_side_become_one_box():
    islands = MultiPolygon([box(130 + i * 0.5, 30, 130.1 + i * 0.5, 30.1) for i in range(40)])
    assert len(search_boxes(islands)) == 40
    boxes = grouped_search_boxes(islands)
    assert boxes == [(130.0, 30.0, 149.6, 30.1)]


def test_parts_either_side_of_the_date_line_are_kept_apart():
    fiji = MultiPolygon([box(177, -19, 179.9, -16), box(-180, -17, -178, -15)])
    boxes = grouped_search_boxes(fiji)
    assert len(boxes) == 2
    assert all(east - west < 5 for west, _, east, _ in boxes)


def test_wide_groups_are_cut_into_pieces():
    wide = MultiPolygon([box(10, 0, 11, 1), box(140, 0, 141, 1)])
    boxes = grouped_search_boxes(wide, max_width=60)
    assert len(boxes) == 3 and boxes[0][0] == 10 and boxes[-1][2] == 141
