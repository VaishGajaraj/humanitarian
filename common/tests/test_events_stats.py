import numpy as np

from hcommon import gridded, stats, ucdp

from fixtures.daily_files import GED_ROWS, chirps_like


def test_coarsen_needs_every_fine_cell(tmp_path):
    values = np.ones((2, 10, 10))
    values[0, 0, 0] = np.nan  # one fine cell missing in the first 0.25 cell of month 1
    values[1] *= 3
    path = tmp_path / "c.nc"
    chirps_like(path, values)
    box = gridded.Box(i0=-720, i1=-718, j0=-240, j1=-238)
    got = gridded.read_monthly_coarsened(path, "precip", box)
    assert got.shape == (2, 2, 2)
    assert np.isnan(got[0, 0, 0]) and got[0, 1, 1] == 1 and (got[1] == 3).all()


def test_ucdp_rows(tmp_path):
    path = tmp_path / "ged.csv"
    path.write_text(GED_ROWS)
    events, note = ucdp.read(path)
    assert note == {"read": 3, "unreadable": 1}
    assert events[0].sources == 3 and events[0].where_prec == 1
    assert events[1].sources is None and events[1].where_prec == 6


def test_within_slope_and_permutation():
    x = [1, 2, 3, 10, 11, 12]
    y = [1, 2, 3, 0, 1, 2]  # same slope inside each group, different levels
    groups = ["a", "a", "a", "b", "b", "b"]
    assert abs(stats.within_slope(y, x, groups) - 1) < 1e-9
    slope, p = stats.permutation_within(y, x, groups, draws=200, seed=0)
    assert slope > 0.99 and p < 0.2


def test_two_way_slope_ignores_unit_and_period_levels():
    rng = np.random.default_rng(1)
    x = rng.normal(size=(30, 8))
    y = 0.5 * x + np.arange(30)[:, None] + np.arange(8)[None, :]
    assert abs(stats.two_way_slope(y, x) - 0.5) < 1e-9
    est, lo, hi = stats.two_way_bootstrap(y, x, draws=100, seed=0)
    assert lo <= est <= hi


def test_permutation_same_whatever_the_hash_seed():
    """The p-value must not depend on Python's string hash order (it once did: the
    groups were walked in set order, which changes from one run to the next)."""

    import os
    import subprocess
    import sys

    code = ("from hcommon import stats\n"
            "y=[1,3,2,5,4,6,2,8,1,9]; x=[0,1,1,2,2,3,1,4,0,5]; g=list('aabbccddee')\n"
            "print(stats.permutation_within(y,x,g,draws=200,seed=0)[1])")
    out = set()
    for seed in ("1", "2", "3"):
        env = {**os.environ, "PYTHONHASHSEED": seed}
        out.add(subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, check=True).stdout)
    assert len(out) == 1


def test_two_way_bootstrap_periods_runs_and_keeps_estimate():
    """MADE-UP DATA FOR TESTING THE CODE ONLY (inline numbers below)."""

    import numpy as np

    from hcommon import stats

    rng = np.random.default_rng(1)
    x = rng.normal(size=(30, 8))
    y = 0.5 * x + rng.normal(scale=0.1, size=(30, 8))
    a = stats.two_way_bootstrap(y, x, draws=100, seed=0)
    b = stats.two_way_bootstrap(y, x, draws=100, seed=0, periods=True)
    assert a[0] == b[0]
    assert b[1] < a[0] < b[2]


def test_two_way_bootstrap_blocks_widen_when_neighbours_copy_each_other():
    """MADE-UP DATA FOR TESTING THE CODE ONLY (inline numbers below).

    Ten independent units, each copied four times as if four neighbouring cells shared
    one weather: resampling single rows pretends there are 40 units, resampling the
    blocks knows there are 10, so its interval must be wider."""

    import numpy as np
    import pytest

    from hcommon import stats

    rng = np.random.default_rng(2)
    x = np.repeat(rng.normal(size=(10, 12)), 4, axis=0)
    y = 0.3 * x + np.repeat(rng.normal(size=(10, 12)), 4, axis=0)
    blocks = [k // 4 for k in range(40)]
    single = stats.two_way_bootstrap(y, x, draws=300, seed=0)
    blocked = stats.two_way_bootstrap(y, x, draws=300, seed=0, blocks=blocks)
    assert single[0] == blocked[0]
    assert (blocked[2] - blocked[1]) > 1.5 * (single[2] - single[1])
    with pytest.raises(ValueError):
        stats.two_way_bootstrap(y, x, blocks=[0, 1])


def test_period_permutation_finds_a_real_link_and_not_a_fake_one():
    """MADE-UP DATA FOR TESTING THE CODE ONLY (inline numbers below)."""

    import numpy as np

    from hcommon import stats

    rng = np.random.default_rng(3)
    x = rng.normal(size=(50, 20))
    linked = 0.5 * x + rng.normal(size=(50, 20))
    unlinked = rng.normal(size=(50, 20))
    slope, p = stats.period_permutation(linked, x, draws=200, seed=0)
    assert slope > 0.3 and p < 0.01
    _, p_null = stats.period_permutation(unlinked, x, draws=200, seed=0)
    assert p_null > 0.05
    assert stats.period_permutation(linked, x, draws=50, seed=1) == stats.period_permutation(linked, x, draws=50, seed=1)


def test_unit_trends_remove_a_fake_link_that_plain_fixed_effects_keep():
    """MADE-UP DATA FOR TESTING THE CODE ONLY (inline numbers below).

    Each unit's rain and outcome share a unit-specific trend but no season-by-season
    link: plain two-way effects find a slope, unit trends remove it."""

    import numpy as np

    from hcommon import stats

    rng = np.random.default_rng(4)
    units, periods = 60, 20
    t = np.arange(periods)
    drift = rng.normal(size=(units, 1)) * t / periods
    x = drift + rng.normal(scale=0.3, size=(units, periods))
    y = -drift + rng.normal(scale=0.3, size=(units, periods))
    plain = stats.panel_slopes(y, [x])[0]
    trended = stats.panel_slopes(y, [x], unit_trends=True)[0]
    assert plain < -0.3 and abs(trended) < 0.1
    r = stats.residualize_panel(x, unit_trends=True)
    assert np.allclose(r.mean(axis=0), 0, atol=1e-8) and np.allclose(r.mean(axis=1), 0, atol=1e-8)


def test_panel_bootstrap_recovers_a_real_slope_with_several_regressors():
    """MADE-UP DATA FOR TESTING THE CODE ONLY (inline numbers below)."""

    import numpy as np

    from hcommon import stats

    rng = np.random.default_rng(5)
    a, b = rng.normal(size=(40, 15)), rng.normal(size=(40, 15))
    y = 0.8 * a + rng.normal(scale=0.5, size=(40, 15))
    (ea, la, ha), (eb, lb, hb) = stats.panel_bootstrap(y, [a, b], unit_trends=True,
                                                       blocks=[k // 4 for k in range(40)], draws=200)
    assert la > 0.5 and lb < 0 < hb


def test_float_noise_does_not_make_a_zero_difference_lower():
    # 0.1 + 0.2 + 0.3 summed in two orders differ by float noise; the true difference is zero
    diffs = stats.unit_differences({"a": [(True, 0.1), (True, 0.2), (True, 0.3), (False, 0.2), (False, 0.2), (False, 0.2)]})
    assert diffs["a"] == 0.0
    units = {k: [(True, 1.0), (True, 1.0), (True, 1.0), (False, 1.0), (False, 1.0), (False, 1.0)] for k in "abcdefgh"}
    units["i"] = [(True, 0.1), (True, 0.2), (True, 0.3), (False, 0.2), (False, 0.2), (False, 0.2)]
    _, p, _ = stats.within_unit_permutation(units, draws=200, seed=0)
    assert p == 1.0  # every unit is level, so no draw can be higher than what was seen


def test_permutation_p_is_never_zero():
    import numpy as np

    y = np.arange(12, dtype=float)
    _, p = stats.permutation_within(y, y, [0] * 12, draws=50, seed=0)
    assert p == 1 / 51
