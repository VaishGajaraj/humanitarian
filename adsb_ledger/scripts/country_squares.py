"""Which countries each 1-degree square covers, and by how much (Natural Earth 1:50m).

    python country_squares.py OUT.csv

Writes lat0,lon0,iso3,frac,area_km2: the share of the square's area inside the country
and the land area of that part, using a spherical cos(latitude) area for each square.
Squares with no land are left out. Outlines are downloaded each run and not kept.
"""
from __future__ import annotations

import json
import math
import sys
import urllib.request

from shapely.geometry import box, shape
from shapely.strtree import STRtree

URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
    "ne_50m_admin_0_countries.geojson"
)


def main(out: str) -> None:
    with urllib.request.urlopen(URL, timeout=180) as r:  # noqa: S310 (fixed https host)
        data = json.loads(r.read())
    geoms, codes = [], []
    for f in data["features"]:
        p = f["properties"]
        code = next((str(p.get(k) or "").upper() for k in ("ISO_A3", "ADM0_A3")
                     if len(str(p.get(k) or "")) == 3 and str(p.get(k)) != "-99"), None)
        if code:
            geoms.append(shape(f["geometry"]).buffer(0))
            codes.append(code)
    tree = STRtree(geoms)
    R = 6371.0
    with open(out, "w") as fh:
        fh.write("lat0,lon0,iso3,frac,area_km2\n")
        for lat0 in range(-90, 90):
            sq_km2 = R * R * math.radians(1) * (math.sin(math.radians(lat0 + 1)) - math.sin(math.radians(lat0)))
            for lon0 in range(-180, 180):
                sq = box(lon0, lat0, lon0 + 1, lat0 + 1)
                for i in tree.query(sq):
                    frac = geoms[i].intersection(sq).area  # square is 1 deg2 in plate carree
                    if frac > 1e-6:
                        fh.write(f"{lat0},{lon0},{codes[i]},{frac:.5f},{frac * sq_km2:.1f}\n")


if __name__ == "__main__":
    main(sys.argv[1])
