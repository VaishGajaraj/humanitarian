"""Set two country-by-period ledgers side by side.

Many questions in this repository are "where was A missing and B missing at once?":
free radar and open flight tracking, satellite coverage and conflict events, drought
and unrest. ``join_dark`` joins any two such tables on (iso3, quarter) and marks the
rows where both are at or above a darkness threshold. Each side supplies its own rule
for turning a row into a share between 0 and 1, so the tables need not share columns.
First used by ``adsb_ledger/scripts/overlap_radar.py``.
"""

from __future__ import annotations

from typing import Callable, Iterable


def join_dark(a: Iterable[dict], b: Iterable[dict],
              a_dark: Callable[[dict], float], b_dark: Callable[[dict], float],
              threshold: float = 0.25, keys: tuple[str, str] = ("iso3", "quarter")) -> list[dict]:
    """Join two ledgers on ``keys`` and mark where both are dark.

    Returns one row per key present in both, sorted by key, with ``a_dark`` and
    ``b_dark`` (the two shares), ``dark_both`` (1 when both are at or above
    ``threshold``) and the two source rows as ``a_row`` and ``b_row``.
    """

    index = {tuple(r[k] for k in keys): r for r in b}
    out = []
    for r in a:
        key = tuple(r[k] for k in keys)
        if key not in index:
            continue
        da, db = a_dark(r), b_dark(index[key])
        row = dict(zip(keys, key))
        row.update(a_dark=da, b_dark=db, dark_both=int(da >= threshold and db >= threshold),
                   a_row=r, b_row=index[key])
        out.append(row)
    return sorted(out, key=lambda x: tuple(x[k] for k in keys))
