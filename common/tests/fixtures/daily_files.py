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


def chirps_like(path, values):
    """values: [month, lat, lon] on a 0.05 degree grid starting at 60 S, 180 W."""

    values = np.asarray(values, dtype="float32")
    with h5py.File(path, "w") as f:
        f["latitude"] = (-60 + 0.025 + 0.05 * np.arange(values.shape[1])).astype("float32")
        f["longitude"] = (-180 + 0.025 + 0.05 * np.arange(values.shape[2])).astype("float32")
        d = f.create_dataset("precip", data=np.where(np.isnan(values), -9999, values).astype("float32"))
        d.attrs["_FillValue"] = np.array([-9999], dtype="float32")


GED_HEADER = ("id,date_start,latitude,longitude,where_prec,number_of_sources,type_of_violence,best,country\n")
GED_ROWS = GED_HEADER + ("1,2010-07-02,1,2,1,3,1,4,Nowhere\n"
                         "2,2010-07-03,1,2,6,-1,2,0,Nowhere\n"
                         "3,not-a-date,1,2,1,1,1,1,Nowhere\n")
