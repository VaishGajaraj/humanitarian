"""Do two independent rainfall records agree on how wet a season was, area by area?

Measures, per area and season year (definitions in PREREGISTRATION.md):

- D: mean over the area's cells of |z(PERSIANN) - z(CMORPH)|, each z a cell's season
  total standardised against that product's own record for that cell;
- F: share of cells flagged dry (z below -0.84) by exactly one product;
- cells: how many cells had at least 90% of days in both products that season.
"""

from __future__ import annotations

import calendar

from hcommon.gridded import Box
from hcommon.periods import season_months

DRY_Z = -0.84
MIN_VALID_SHARE = 0.9
MIN_YEARS_FOR_Z = 10


def area_cells(outline, box: Box, cell: float = 0.25):
    """Row and column indices, into arrays of the box, of cells centred in the outline."""

    import numpy as np

    from hcommon.grid import cells_with_centre_in

    found = [(j - box.j0, i - box.i0) for i, j in cells_with_centre_in(outline, cell)
             if box.i0 <= i < box.i1 and box.j0 <= j < box.j1]
    rows = np.array([r for r, _ in found], dtype=int)
    cols = np.array([c for _, c in found], dtype=int)
    return rows, cols


def season_totals(sums, valid, first_year: int, season_years: list[int], months: tuple[int, ...], rows, cols):
    """totals[y, c] (mm) and enough[y, c] (at least 90% of the season's days present)
    for one product. ``sums``/``valid`` are [year, month, j, i] starting at first_year."""

    import numpy as np

    totals = np.zeros((len(season_years), rows.size))
    days_present = np.zeros((len(season_years), rows.size))
    days_expected = np.zeros(len(season_years))
    for k, season_year in enumerate(season_years):
        for year, month in season_months(season_year, months):
            y = year - first_year
            totals[k] += sums[y, month - 1][rows, cols]
            days_present[k] += valid[y, month - 1][rows, cols]
            days_expected[k] += calendar.monthrange(year, month)[1]
    enough = days_present >= MIN_VALID_SHARE * days_expected[:, None]
    return totals, enough


def standardise(totals, ok):
    """z per cell against that cell's own seasons where ``ok``; NaN where not ok, or
    where the cell has fewer than MIN_YEARS_FOR_Z usable seasons or no spread."""

    import warnings

    import numpy as np

    values = np.where(ok, totals, np.nan)
    usable = ok.sum(axis=0) >= MIN_YEARS_FOR_Z
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # all-NaN cells are dropped below
        mean = np.nanmean(values, axis=0)
        sd = np.nanstd(values, axis=0, ddof=1)
        z = (values - mean) / sd
    z[:, ~usable | ~(sd > 0)] = np.nan
    return z


def measures(z_a, z_b) -> list[dict]:
    """Per season (row): D, F and the number of cells used."""

    import numpy as np

    out = []
    for za, zb in zip(z_a, z_b):
        both = ~(np.isnan(za) | np.isnan(zb))
        n = int(both.sum())
        if n == 0:
            out.append({"cells": 0, "D": float("nan"), "F": float("nan"), "mean_z_a": float("nan"),
                        "mean_z_b": float("nan")})
            continue
        dry_a, dry_b = za[both] < DRY_Z, zb[both] < DRY_Z
        out.append({"cells": n,
                    "D": float(np.mean(np.abs(za[both] - zb[both]))),
                    "F": float(np.mean(dry_a != dry_b)),
                    "mean_z_a": float(np.mean(za[both])),
                    "mean_z_b": float(np.mean(zb[both]))})
    return out
