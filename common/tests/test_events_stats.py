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
