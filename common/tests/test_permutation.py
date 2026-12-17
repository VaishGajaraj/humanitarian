from hcommon import stats


def test_unit_differences_and_min_each():
    units = {"a": [(True, 0.2), (True, 0.4), (False, 0.9), (False, 0.7)],
             "b": [(True, 0.5), (False, 0.5)]}
    d = stats.unit_differences(units, min_each=2)
    assert list(d) == ["a"]
    assert abs(d["a"] - (0.3 - 0.8)) < 1e-12


def test_permutation_finds_a_clear_drop_and_not_a_null():
    drop = {k: [(True, 0.1)] * 4 + [(False, 0.9)] * 4 for k in range(25)}
    obs, p, n = stats.within_unit_permutation(drop, draws=300, seed=1, min_each=3)
    assert n == 25 and obs < -0.7 and p < 0.01
    flat = {k: [(True, 0.5)] * 4 + [(False, 0.5)] * 4 for k in range(25)}
    obs, p, n = stats.within_unit_permutation(flat, draws=300, seed=1, min_each=3)
    assert obs == 0 and p == 1.0
