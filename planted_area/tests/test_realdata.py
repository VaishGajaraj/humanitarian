from collections import namedtuple
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

from planted_area import realdata

S = namedtuple("S", "path acquired")
DATA = Path(__file__).resolve().parents[1] / "data" / "cfsam_harvested_area.csv"


def scenes(orbit, n, year):
    return [S(orbit, datetime(year, 5, 1) + timedelta(days=6 * i)) for i in range(n)]


def test_truth_matches_the_amendment_table():
    truth = realdata.load_truth(DATA)
    assert truth[("North Darfur", 2019)] == 511
    assert truth[("Central Darfur", 2020)] == 383
    assert round(truth[("West Darfur", 2021)], 1) == 219.3
    changes = realdata.truth_changes(truth, realdata.H2_STATES, realdata.H2_YEARS)
    assert len(changes) == 10
    signs = {key: np.sign(value) for key, value in changes.items()}
    assert signs[("Central Darfur", 2020)] == -1
    assert sum(sign > 0 for sign in signs.values()) == 4  # nine of ten move with the year


def test_unverified_rows_are_skipped():
    truth = realdata.load_truth(DATA, sector="semi-mechanized")
    assert ("Gedaref", 2019) not in truth
    assert ("Gedaref", 2020) in truth


def test_orbit_is_the_busiest_and_needs_six_every_year():
    by_year = {2019: scenes(7, 8, 2019) + scenes(50, 9, 2019), 2020: scenes(7, 8, 2020) + scenes(50, 9, 2020)}
    assert realdata.choose_orbit(by_year) == 50
    by_year[2020] = scenes(7, 8, 2020) + scenes(50, 5, 2020) + scenes(50, 0, 2020)
    by_year[2019] = scenes(50, 20, 2019) + scenes(7, 8, 2019)
    assert realdata.choose_orbit(by_year) is None  # best orbit short in 2020: dropped
    assert realdata.choose_orbit({2019: []}) is None


def test_equal_scenes_trims_to_the_smallest_year_evenly():
    by_year = {2019: scenes(3, 10, 2019), 2020: scenes(3, 6, 2020)}
    picked = realdata.equal_scenes(by_year, 3)
    assert [len(v) for v in picked.values()] == [6, 6]
    assert picked[2019][0] == by_year[2019][0] and picked[2019][-1] == by_year[2019][-1]
    with pytest.raises(ValueError):
        realdata.even_pick([1, 2], 3)


def test_state_shares_put_half_the_reference_above():
    rng = np.random.default_rng(0)
    base = rng.normal(size=4000)
    shares = realdata.state_shares({2019: base, 2020: base + 0.5, 2021: base - 0.5}, 2019)
    assert shares[2019] == pytest.approx(0.5, abs=0.01)
    assert shares[2020] > 0.6 and shares[2021] < 0.4


def test_score_counts_direction_and_ranks():
    changes = {("A", 2020): 0.5, ("A", 2021): -0.2, ("B", 2020): 0.1, ("B", 2021): -0.4, ("C", 2020): -0.3, ("C", 2021): -0.1}
    shares = {"A": {2019: 0.5, 2020: 0.7, 2021: 0.6}, "B": {2019: 0.5, 2020: 0.55, 2021: 0.3}, "C": {2019: 0.5, 2020: 0.6, 2021: 0.5}}
    result = realdata.score_h2(shares, changes, (2019, 2020, 2021))
    assert result["pairs"] == 6 and result["agree"] == 5
    assert result["passes"]
    assert result["rank_correlation_by_change"][2020] == pytest.approx(0.5)
    shares.pop("C")
    result = realdata.score_h2(shares, changes, (2019, 2020, 2021))
    assert result["states_missing"] == ["C"] and result["pairs"] == 4
