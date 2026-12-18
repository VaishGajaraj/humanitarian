"""MADE-UP DATA FOR TESTING THE CODE ONLY.

Hand-written events and interval records to check the part 3 bookkeeping. The values
mean nothing and describe no real place or event.
"""

from datetime import date

from climex import events as ev
from climex import gdelt_compare as gc


class E:
    def __init__(self, day, lat=0.0, lon=0.0, feature="A"):
        self.day, self.lat, self.lon, self.feature = day, lat, lon, feature


def test_months_cover_the_window():
    m = gc.months()
    assert m[0] == (2013, 11) and m[-1] == (2024, 12) and len(m) == 134


def test_monthly_rows_and_g1_on_identical_series():
    area = gc.study.PAIRS[0].treated
    found = [E(date(2014, 1 + k % 12, 1)) for k in range(40)] + [E(date(2019, 3, 2))] * 5
    rows = gc.monthly_rows({area: found}, {area: found})
    mine = [r for r in rows if r["area"] == area]
    assert len(mine) == 134 and sum(r["gdelt_events"] for r in mine) == 45
    result = gc.g1(rows)
    first = next(r for r in result["by_area"] if r["area"] == area)
    assert first["spearman_detrended"] > 0.99 and first["tracks"]


def test_g2_shares_and_cells():
    area = gc.study.PAIRS[0].treated
    g = [E(date(2015, 1, 1), 1.0, 1.0, "X")] * 3 + [E(date(2015, 1, 1), 2.0, 2.0, "Y")]
    out = {r["area"]: r for r in gc.g2({area: g}, {area: g})}
    assert out[area]["gdelt_share_at_top_place"] == 0.75 and out[area]["gdelt_cells_with_events"] == 2


def test_chance_hits_and_pass_mark():
    r = {"area": "a"}
    for name in ("this", "previous", "next"):
        for p in ("persiann", "cmorph", "chirps"):
            r[f"{name}_lo_{p}"], r[f"{name}_hi_{p}"] = -1.0, 1.0
    r["this_lo_persiann"], r["this_hi_persiann"] = -2.0, -0.5
    r["this_lo_chirps"], r["this_hi_chirps"] = -2.0, -0.1
    hits = ev.chance_hits([r])
    assert hits["intervals"] == 9 and hits["excluding_zero"] == 2 and hits["expected_by_chance"] == 0.45
    assert ev.decisive_passes(r)
    r["next_lo_chirps"] = 0.2
    assert not ev.decisive_passes(r)
