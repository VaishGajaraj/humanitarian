"""Reading a box out of global 0.25 degree netCDF4 files (HDF5 inside) with h5py.

Written for NOAA's PERSIANN-CDR and CMORPH-CDR daily rainfall files, which share one
grid: 1440 longitudes from 0.125 to 359.875 and 480 latitudes between 59.875 S and
59.875 N. PERSIANN stores (time, lon, lat) with latitudes north to south; CMORPH stores
(time, lat, lon) with latitudes south to north. ``read_daily`` hides both and returns an
array indexed [j, i] on the shared global grid (see ``grid``), with NaN where missing.
"""

from __future__ import annotations

from dataclasses import dataclass

CELL = 0.25


@dataclass(frozen=True)
class Box:
    """A box of global grid cells: i in [i0, i1), j in [j0, j1). i may be negative
    (west of Greenwich)."""

    i0: int
    i1: int
    j0: int
    j1: int

    @property
    def shape(self) -> tuple[int, int]:
        return self.j1 - self.j0, self.i1 - self.i0


def _column_indices(box: Box):
    import numpy as np

    # File column c holds longitude (c + 0.5) * 0.25 east of Greenwich, so global i maps
    # to column i mod 1440.
    return np.arange(box.i0, box.i1) % 1440


def read_daily(path, variable: str, box: Box):
    """One day's values over the box, as float32 [j, i] with NaN for missing."""

    import h5py
    import numpy as np

    with h5py.File(path, "r") as handle:
        data = handle[variable]
        lats = handle["lat"][:]
        raw = data[0]
        attrs = {k: data.attrs[k] for k in data.attrs}
        if raw.shape == (lats.size, 1440):
            lat_first = True
        elif raw.shape == (1440, lats.size):
            lat_first = False
        else:
            raise ValueError(f"unexpected shape {raw.shape} for {variable}")
        grid = raw if lat_first else raw.T  # now [lat, lon]
        values = grid.astype("float32")
        for key in ("_FillValue", "missing_value"):
            if key in attrs:
                for missing in np.atleast_1d(attrs[key]):
                    values[grid == missing] = np.nan
        values[values < 0] = np.nan
        if "scale_factor" in attrs:
            values *= float(np.atleast_1d(attrs["scale_factor"])[0])
        if "add_offset" in attrs:
            values += float(np.atleast_1d(attrs["add_offset"])[0])
        # Global row j holds latitude (j + 0.5) * 0.25; map file rows to it.
        rows = np.floor(lats / CELL).astype(int)
        order = {int(j): r for r, j in enumerate(rows)}
        missing_rows = [j for j in range(box.j0, box.j1) if j not in order]
        if missing_rows:
            raise ValueError(f"rows {missing_rows[:3]}... are outside the file's latitudes")
        row_index = np.array([order[j] for j in range(box.j0, box.j1)])
        return values[np.ix_(row_index, _column_indices(box))]


def read_monthly_coarsened(path, variable: str, box: Box, *, fine: float = 0.05, south: float = -60.0,
                           west: float = -180.0):
    """Monthly totals over the box from a fine regular grid (CHIRPS v3: 0.05 degree,
    latitudes from 60 S, longitudes from 180 W, stored (time, lat, lon)), averaged into
    the shared 0.25 degree cells. A cell is NaN unless every fine cell in it has a value.
    Returns float32 [month, j, i]."""

    import h5py
    import numpy as np

    factor = round(CELL / fine)
    row0 = round((box.j0 * CELL - south) / fine)
    col0 = round((box.i0 * CELL - west) / fine)
    rows, cols = box.shape[0] * factor, box.shape[1] * factor
    with h5py.File(path, "r") as handle:
        data = handle[variable]
        lats = handle["latitude"][:]
        if not (abs(lats[0] - (south + fine / 2)) < 1e-3 and lats[1] > lats[0]):
            raise ValueError("expected latitudes rising from the southern edge")
        raw = data[:, row0:row0 + rows, col0:col0 + cols].astype("float32")
        for key in ("_FillValue", "missing_value"):
            if key in data.attrs:
                for missing in np.atleast_1d(data.attrs[key]):
                    raw[raw == missing] = np.nan
    raw[raw < 0] = np.nan
    blocks = raw.reshape(raw.shape[0], box.shape[0], factor, box.shape[1], factor)
    return blocks.mean(axis=(2, 4))  # NaN wherever any fine cell is missing
