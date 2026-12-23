"""MADE-UP DATA FOR TESTING THE CODE ONLY.

Hand-written rows laid out like GDELT 1.0 daily exports (58 tab-separated columns), and
small made-up series for the block bootstrap. The values mean nothing.
"""

import io
import zipfile
from datetime import date

import numpy as np
import pytest

from hcommon import gdelt, stats


def _row(root, lat, lon, geo=4, sqldate="20200105", added="20200106", feature="F1"):
    f = [""] * 58
    f[1], f[26], f[28], f[33] = sqldate, root + "0", root, "3"
    f[49], f[51], f[53], f[54], f[55], f[56] = str(geo), "XX", str(lat), str(lon), feature, added
    f[57] = "https://example.invalid/a"
    return "\t".join(f)


def _zip(lines):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("x.export.CSV", "\n".join(lines) + "\n")
    return buf.getvalue()


def test_fetch_filter_and_read(tmp_path):
    lines = [_row("19", 10.0, 20.0), _row("19", 10.0, 20.0, feature="F1"),  # duplicate
             _row("19", 50.0, 20.0),  # outside the box
             _row("04", 10.0, 20.0),  # not fighting
             _row("18", 11.0, 21.0, geo=1),  # country-level place
             _row("20", 12.0, 22.0, sqldate="20191101", added="20200106", feature="F2"),  # old news
             _row("18", 13.0, 23.0, feature="F3")]
    got = gdelt.fetch_day(date(2020, 1, 6), tmp_path, roots=("18", "19", "20"), box=(0, 0, 40, 40),
                          fetcher=lambda url, **_: _zip(lines))
    assert got["kept"] == 5 and "20200106" in str(next(tmp_path.glob("*/*.tsv")))
    assert gdelt.fetch_day(date(2020, 1, 6), tmp_path, roots=("18", "19", "20"), box=(0, 0, 40, 40))["status"] == "cached"
    for other in ({"roots": ("18",), "box": (0, 0, 40, 40)}, {"roots": ("18", "19", "20"), "box": (0, 0, 1, 1)}):
        with pytest.raises(ValueError):  # the folder holds another slice; "cached" would return the wrong rows
            gdelt.fetch_day(date(2020, 1, 6), tmp_path, **other)
    events = gdelt.read_events(tmp_path, date(2019, 1, 1), date(2020, 12, 31))
    assert len(events) == 3  # town-level, fresh, in the box (one duplicate still in)
    kept = gdelt.dedupe(events)
    assert len(kept) == 2 and {e.feature for e in kept} == {"F1", "F3"}


def test_detrend_and_block_bootstrap():
    t = np.arange(48, dtype=float)
    assert np.allclose(stats.detrend(3 + 0.5 * t), 0)
    rng = np.random.default_rng(0)
    x = rng.normal(size=120)
    est, lo, hi = stats.block_bootstrap_corr(x, x + 0.1 * rng.normal(size=120), block=12, draws=200)
    assert est > 0.9 and lo > 0.8 and hi <= 1
    est, lo, hi = stats.block_bootstrap_corr(x, rng.normal(size=120), block=12, draws=200)
    assert lo < 0 < hi
    k = stats.moving_block_indexes(10, 4, np.random.default_rng(1))
    assert k.size == 10 and k.min() >= 0 and k.max() <= 9
