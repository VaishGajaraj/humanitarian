"""Shared parts for the research tools in this repository.

Each module does one job and can be used on its own:

- ``periods``: quarters, months and seasons as keys and date ranges.
- ``grid``: the global square grid every ledger here uses (origin 0,0).
- ``regions``: Natural Earth countries and first-level regions, and the grid cells in them.
- ``http``: fetching with retries, and a download cache.
- ``s3``: listing public AWS Open Data buckets without an account.
- ``gridded``: reading a box out of a global 0.25 degree netCDF4 file.
- ``events``: reading dated, located events and placing them in areas.
- ``ledger_io``: writing tables and provenance records the same way everywhere.
- ``safety``: refusing to write shapes or coordinates into public outputs.
- ``ucdp``, ``gdelt``: two conflict-event records.
- ``chirps_pentad``, ``s2ndvi``, ``buildings``: rain, greenness and buildings near points.
- ``stats``: difference in differences, slopes, permutation tests and bootstrap intervals.

Nothing here holds data. Made-up values live only in ``tests/``.
"""

__version__ = "0.1.0"
