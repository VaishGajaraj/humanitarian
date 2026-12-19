import math

import numpy as np

from climex import agreement, gauges, study


def test_every_pair_names_known_areas_and_seasons_line_up():
    for pair in study.PAIRS:
        treated, control = study.AREAS[pair.treated], study.AREAS[pair.control]
        assert treated.season == control.season, pair
        years = study.season_years(treated)
        before, after = study.periods(pair, years)
        assert pair.onset not in before + after
        assert len(before) >= 5 and len(after) >= 5


def test_season_years_skip_a_season_that_starts_before_the_record():
    assert study.season_years(study.AREAS["euphrates_tigris"])[0] == study.FIRST_YEAR + 1
    assert study.season_years(study.AREAS["lake_chad"])[0] == study.FIRST_YEAR


def test_season_totals_need_ninety_percent_of_days():
    sums = np.zeros((1, 12, 1, 2))
    valid = np.zeros((1, 12, 1, 2), dtype=int)
    sums[0, 5:9, 0, :] = 10.0
    valid[0, 5:9, 0, 0] = [30, 31, 31, 30]   # complete
    valid[0, 5:9, 0, 1] = [30, 31, 31, 10]   # short
    totals, enough = agreement.season_totals(sums, valid, 2000, [2000], (6, 7, 8, 9), np.array([0, 0]),
                                             np.array([0, 1]))
    assert totals.tolist() == [[40.0, 40.0]]
    assert enough.tolist() == [[True, False]]


def test_measures_disagreement_and_dry_flags():
    years = agreement.MIN_YEARS_FOR_Z
    a = np.arange(years, dtype=float)[:, None].repeat(2, axis=1)
    b = a.copy()
    b[:, 1] = a[::-1, 1]  # second cell: the other record ranks the years the opposite way
    ok = np.ones_like(a, dtype=bool)
    za, zb = agreement.standardise(a, ok), agreement.standardise(b, ok)
    first = agreement.measures(za, zb)[0]
    assert first["cells"] == 2
    assert first["D"] > 0 and math.isclose(abs(za[0, 1] - zb[0, 1]) / 2, first["D"])
    assert first["F"] == 0.5  # first cell dry in both, second dry in one only


def test_standardise_drops_short_records():
    a = np.ones((agreement.MIN_YEARS_FOR_Z - 1, 1))
    assert np.isnan(agreement.standardise(a, np.ones_like(a, dtype=bool))).all()


def test_gauge_parsers():
    stations = gauges.parse_stations("XX000000001  12.5000   14.2500  300.0    PLACE\n")
    assert stations == {"XX000000001": (14.25, 12.5)}
    inventory = gauges.parse_inventory("XX000000001  12.5000   14.2500 PRCP 1950 2024\n"
                                       "XX000000001  12.5000   14.2500 TMAX 1950 2024\n")
    assert inventory == {"XX000000001": (1950, 2024)}
    rows = (b"XX000000001,20100601,PRCP,0,,,G,\n"
            b"XX000000001,20100602,PRCP,5,,X,G,\n"      # failed a quality check
            b"XX000000001,20100603,TMAX,300,,,G,\n"
            b"XX000000001,20100604,PRCP,-9999,,,G,\n"
            b"XX000000001,20090601,PRCP,0,,,G,\n")
    assert gauges.station_days(rows, 2010, 2010) == {(2010, 6): 1}


def test_events_land_in_the_season_named_by_its_last_month():
    from climex import events

    lookup = events.season_of(study.AREAS["euphrates_tigris"])  # November to April
    assert lookup[(2013, 11)] == 2014 and lookup[(2014, 4)] == 2014
    assert (2014, 7) not in lookup


def test_validate_counts_a_one_sided_missing_value_as_a_failure():
    import importlib.util
    from pathlib import Path

    import numpy as np

    path = Path(__file__).resolve().parents[1] / "scripts" / "validate.py"
    spec = importlib.util.spec_from_file_location("climex_validate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.differ(1.0, float("nan")) == float("inf")
    assert mod.differ(np.array([1.0, np.nan]), np.array([1.0, 2.0])) == float("inf")
    assert mod.differ(np.array([1.0, np.nan]), np.array([1.5, np.nan])) == 0.5
    assert mod.differ(float("nan"), float("nan")) == 0.0
