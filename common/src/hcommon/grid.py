"""The global square grid used by every ledger in this repository.

Cells are ``cell`` degrees wide with their origin at longitude 0, latitude 0, so cell
(i, j) spans [i*cell, (i+1)*cell) in longitude and [j*cell, (j+1)*cell) in latitude.
At 0.25 degrees this is the grid of NOAA's PERSIANN-CDR and CMORPH-CDR rainfall files,
whose cell centres sit at .125, .375 and so on.
"""

from __future__ import annotations

import math

EARTH_RADIUS_KM = 6371.0
KM_PER_DEGREE_LAT = 110.57


def cell_index(lon: float, lat: float, cell: float) -> tuple[int, int]:
    """The cell that holds a point. Longitudes in 0 to 360 are folded to -180 to 180."""

    if lon >= 180:
        lon -= 360
    return math.floor(lon / cell), math.floor(lat / cell)


def cell_bounds(i: int, j: int, cell: float) -> tuple[float, float, float, float]:
    """(west, south, east, north) of cell (i, j)."""

    return i * cell, j * cell, (i + 1) * cell, (j + 1) * cell


def cell_center(i: int, j: int, cell: float) -> tuple[float, float]:
    return (i + 0.5) * cell, (j + 0.5) * cell


def cell_box(i: int, j: int, cell: float):
    from shapely.geometry import box

    return box(*cell_bounds(i, j, cell))


def grown_bounds(west: float, south: float, east: float, north: float, km: float) -> tuple[float, float, float, float]:
    """A box grown by ``km`` on every side. Longitude is widened at the box's poleward
    edge, where a degree is shortest, so the grown box covers at least ``km`` everywhere.
    Use it to search an archive for footprints that stop up to ``km`` short of a place."""

    if km <= 0:
        return west, south, east, north
    dlat = km / KM_PER_DEGREE_LAT
    edge = min(max(abs(south), abs(north)) + dlat, 89.0)
    dlon = km / (KM_PER_DEGREE_LAT * max(math.cos(math.radians(edge)), 0.05))
    # Kept inside -180..180: archives refuse a box past the date line (HTTP 400). A place
    # within km of the date line then misses passes on the far side of it, as before.
    return (max(west - dlon, -180.0), max(south - dlat, -90.0),
            min(east + dlon, 180.0), min(north + dlat, 90.0))


def cell_area_km2(j: int, cell: float) -> float:
    """True area of a cell in row j, on a sphere (cells shrink toward the poles)."""

    south, north = math.radians(j * cell), math.radians((j + 1) * cell)
    return EARTH_RADIUS_KM ** 2 * math.radians(cell) * (math.sin(north) - math.sin(south))


def parts(geometry) -> list:
    """The polygons of a geometry, one by one."""

    return list(getattr(geometry, "geoms", [geometry]))


def search_boxes(geometry, *, max_width: float = 60.0) -> list[tuple]:
    """Search boxes that together cover the geometry, none wider than ``max_width``
    degrees. A country whose parts sit on both sides of the date line (Russia, Fiji)
    would otherwise get one box around the whole globe."""

    boxes = []
    for part in parts(geometry):
        west, south, east, north = part.bounds
        pieces = max(1, math.ceil((east - west) / max_width))
        step = (east - west) / pieces
        for i in range(pieces):
            box_ = (west + i * step, south, east if i == pieces - 1 else west + (i + 1) * step, north)
            if box_ not in boxes:
                boxes.append(box_)
    return boxes


def grouped_search_boxes(geometry, *, max_width: float = 60.0) -> list[tuple]:
    """Fewer, larger search boxes for a geometry of many parts (an archipelago at fine
    outlines: Japan has over a hundred). Parts are grouped by which side of the prime
    meridian their middle lies on, each group's envelope is one box, and a box wider than
    ``max_width`` is cut into pieces. A group cannot span the date line, so Fiji or
    Kiribati are not given a box around the globe. The boxes cover more sea than
    ``search_boxes``; callers should drop scenes that miss the geometry itself."""

    groups: dict[bool, list[float]] = {}
    for part in parts(geometry):
        west, south, east, north = part.bounds
        side = (west + east) / 2 >= 0
        g = groups.get(side)
        groups[side] = [west, south, east, north] if g is None else [
            min(g[0], west), min(g[1], south), max(g[2], east), max(g[3], north)]
    boxes = []
    for west, south, east, north in groups.values():
        pieces = max(1, math.ceil((east - west) / max_width))
        step = (east - west) / pieces
        for i in range(pieces):
            box_ = (west + i * step, south, east if i == pieces - 1 else west + (i + 1) * step, north)
            if box_ not in boxes:
                boxes.append(box_)
    return boxes


def grid_cells(geometry, cell: float) -> list:
    """Square cells of ``cell`` degrees on the global grid that share some area with the
    geometry (a cell that only touches the border is left out). Each part of the
    geometry is gridded on its own, so a country across the date line is not gridded
    around the whole globe."""

    from shapely.geometry import box

    seen, cells = set(), []
    for part in parts(geometry):
        west, south, east, north = part.bounds
        i0, j0 = math.floor(west / cell), math.floor(south / cell)
        j = j0
        while j * cell < north:
            i = i0
            while i * cell < east:
                if (i, j) not in seen:
                    square = box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell)
                    if square.intersects(geometry) and square.intersection(geometry).area > 0:
                        seen.add((i, j))
                        cells.append(square)
                i += 1
            j += 1
    return cells


def cells_with_centre_in(geometry, cell: float) -> list[tuple[int, int]]:
    """Indices (i, j) of cells whose centre lies inside the geometry.

    Used where each cell must belong to one area only, for example when gridded rainfall
    is summed by region: a cell on a border goes to the region holding its centre."""

    import numpy as np
    from shapely import contains_xy

    west, south, east, north = geometry.bounds
    i0, i1 = math.floor(west / cell), math.ceil(east / cell)
    j0, j1 = math.floor(south / cell), math.ceil(north / cell)
    ii, jj = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1), indexing="ij")
    xs, ys = (ii + 0.5) * cell, (jj + 0.5) * cell
    inside = contains_xy(geometry, xs.ravel(), ys.ravel())
    return [(int(i), int(j)) for i, j, ok in zip(ii.ravel(), jj.ravel(), inside) if ok]
