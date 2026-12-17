"""MADE-UP DATA FOR TESTING THE CODE ONLY.

Tiny files laid out like the two NOAA daily rainfall records, so the reader can be
checked without a download. The numbers mean nothing.
"""

from __future__ import annotations

import h5py
import numpy as np


def persiann_like(path, values):
    """values: [lat, lon], latitudes from 1.125 down in steps of a quarter degree, longitudes from 0.125 up."""

    values = np.asarray(values, dtype="float32")
    with h5py.File(path, "w") as f:
        f["lat"] = 1.125 - 0.25 * np.arange(values.shape[0])
        f["lon"] = 0.125 + 0.25 * np.arange(values.shape[1])
        d = f.create_dataset("precipitation", data=values.T[None, :, :])  # (time, lon, lat)
        d.attrs["_FillValue"] = np.float32(-1)
        d.attrs["missing_value"] = np.float32(-9999)


def cmorph_like(path, values):
    """values: [lat, lon], latitudes from 0.125 up in steps of a quarter degree; stored x10 as int16."""

    values = np.asarray(values, dtype="float64")
    with h5py.File(path, "w") as f:
        f["lat"] = 0.125 + 0.25 * np.arange(values.shape[0])
        f["lon"] = 0.125 + 0.25 * np.arange(values.shape[1])
        stored = np.where(np.isnan(values), -999, np.round(values * 10)).astype("int16")
        d = f.create_dataset("cmorph", data=stored[None, :, :])
        d.attrs["scale_factor"] = np.float32(0.1)
        d.attrs["_FillValue"] = np.int16(-999)
