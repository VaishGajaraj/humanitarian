from hcommon.compare import join_dark


def test_join_dark_needs_both_and_drops_unmatched():
    a = [{"iso3": "AAA", "quarter": "2024Q1", "x": 0.5}, {"iso3": "BBB", "quarter": "2024Q1", "x": 0.5},
         {"iso3": "CCC", "quarter": "2024Q1", "x": 0.9}]
    b = [{"iso3": "BBB", "quarter": "2024Q1", "y": 0.1}, {"iso3": "AAA", "quarter": "2024Q1", "y": 0.3}]
    out = join_dark(a, b, lambda r: r["x"], lambda r: r["y"], threshold=0.25)
    assert [(r["iso3"], r["dark_both"]) for r in out] == [("AAA", 1), ("BBB", 0)]
    assert out[0]["b_row"]["y"] == 0.3
