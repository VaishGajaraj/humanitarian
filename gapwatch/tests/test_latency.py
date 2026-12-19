"""first_look_days and the bootstrap ratio, on made-up scenes in the open South Atlantic."""

from datetime import date

from hcommon.events import Event

from gapwatch import latency


def square(w, s, e, n):
    return {"type": "Polygon", "coordinates": [[[w, s], [e, s], [e, n], [w, n], [w, s]]]}


ITEMS = [
    {"day": date(2023, 1, 5), "geometry": square(-20, -40, -19, -39)},
    {"day": date(2023, 1, 20), "geometry": square(-20, -40, -19, -39)},
    {"day": date(2023, 1, 2), "geometry": square(-10, -40, -9, -39)},
]


def test_first_scene_on_or_after_the_event_over_its_point():
    events = [Event(date(2023, 1, 3), -39.5, -19.5, 1), Event(date(2023, 1, 6), -39.5, -19.5, 1),
              Event(date(2023, 1, 21), -39.5, -19.5, 1), Event(date(2023, 1, 1), -39.5, -9.5, 1)]
    assert latency.first_look_days(events, ITEMS) == [2, 14, None, 1]


def test_horizon_cuts_late_scenes():
    events = [Event(date(2023, 1, 1), -39.5, -19.5, 1)]
    assert latency.first_look_days(events, ITEMS, horizon=3) == [None]


def test_summary_counts_censored_events():
    s = latency.summary([1, 2, None, 4], horizon=120)
    assert s["events"] == 4 and s["share_censored"] == 0.25 and s["median"] == 3.0


def test_ratio_of_medians_is_reproducible_and_brackets_the_ratio():
    a, b = [10] * 50 + [20] * 50, [2] * 50 + [4] * 50
    r1, r2 = latency.ratio_of_medians(a, b), latency.ratio_of_medians(a, b)
    assert r1 == r2 and r1["low"] <= r1["ratio"] <= r1["high"] and r1["ratio"] == 5.0


def test_summary_counts_already_censored_values_too():
    assert latency.summary([1, 121, 121, 4], horizon=120)["share_censored"] == 0.5
