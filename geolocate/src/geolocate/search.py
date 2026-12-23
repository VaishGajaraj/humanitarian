"""Search an area for every place where a set of clues occurs together.

The area is cut into square cells. A cell is a candidate when every clue kind has
at least one feature within `radius` metres of its centre. Touching candidate cells
(8-neighbour) form one candidate site, because an analyst would check them with one
look at the imagery. The number of sites is the answer to "how many places would I
have to check?", which is what decides whether a clue search is worth running.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import shapely
from scipy import ndimage

from .features import LocalFrame


@dataclass(frozen=True)
class Grid:
    x0: float  # centre of the first cell, metres
    y0: float
    cell: float
    nx: int
    ny: int

    @classmethod
    def over(cls, frame: LocalFrame, west: float, south: float, east: float, north: float, cell: float = 50.0):
        (xa, xb), (ya, yb) = frame.to_xy([west, east], [south, north])
        nx = int(np.ceil((xb - xa) / cell))
        ny = int(np.ceil((yb - ya) / cell))
        return cls(xa + cell / 2, ya + cell / 2, cell, nx, ny)

    def centres(self) -> tuple[np.ndarray, np.ndarray]:
        xs = self.x0 + self.cell * np.arange(self.nx)
        ys = self.y0 + self.cell * np.arange(self.ny)
        gx, gy = np.meshgrid(xs, ys)  # shape (ny, nx)
        return gx.ravel(), gy.ravel()

    def index_of(self, x: float, y: float) -> int | None:
        i = int(round((x - self.x0) / self.cell))
        j = int(round((y - self.y0) / self.cell))
        if 0 <= i < self.nx and 0 <= j < self.ny:
            return j * self.nx + i
        return None

    @property
    def size(self) -> int:
        return self.nx * self.ny


def near_masks(kind_geoms: dict[str, np.ndarray], grid: Grid, radius: float) -> dict[str, np.ndarray]:
    """For each kind, which cells have a feature of that kind within `radius` metres."""
    px, py = grid.centres()
    points = shapely.points(px, py)
    out = {}
    for kind, geoms in kind_geoms.items():
        mask = np.zeros(grid.size, dtype=bool)
        if len(geoms):
            tree = shapely.STRtree(geoms)
            hit_points, _ = tree.query(points, predicate="dwithin", distance=radius)
            mask[np.unique(hit_points)] = True
        out[kind] = mask
    return out


def kinds_near(kind_geoms: dict[str, np.ndarray], x: float, y: float, radius: float) -> set[str]:
    """Clue kinds with at least one feature within `radius` metres of (x, y)."""
    point = shapely.Point(x, y)
    found = set()
    for kind, geoms in kind_geoms.items():
        if len(geoms) and np.any(shapely.dwithin(geoms, point, radius)):
            found.add(kind)
    return found


@dataclass
class Result:
    labels: np.ndarray  # (ny, nx) site number per cell, 0 = not a candidate
    n_sites: int
    n_cells: int

    def site_of(self, cell_index: int | None, grid: Grid) -> int:
        if cell_index is None:
            return 0
        return int(self.labels.ravel()[cell_index])


EIGHT = np.ones((3, 3), dtype=int)


def search(masks: dict[str, np.ndarray], clues: list[str], grid: Grid, min_match: int | None = None) -> Result:
    """Candidate sites where every clue in `clues` is near.

    With `min_match`, a cell needs only that many of the clues, which allows for one
    clue that was misread or is missing from the map. At least one clue is needed: with
    none, every cell would count as a match.
    """
    if not clues:
        raise ValueError("a search needs at least one clue")
    need = len(clues) if min_match is None else max(1, min(min_match, len(clues)))
    score = np.zeros(grid.size, dtype=int)
    for kind in clues:
        score += masks[kind]
    combined = score >= need
    labels, n = ndimage.label(combined.reshape(grid.ny, grid.nx), structure=EIGHT)
    return Result(labels=labels, n_sites=int(n), n_cells=int(combined.sum()))


def site_table(result: Result, grid: Grid, frame: LocalFrame) -> list[dict]:
    """One row per candidate site: centre (lon, lat) and area, smallest first."""
    if result.n_sites == 0:
        return []
    idx = np.arange(1, result.n_sites + 1)
    cy, cx = np.array(ndimage.center_of_mass(np.ones_like(result.labels), result.labels, idx)).T
    counts = ndimage.sum(np.ones_like(result.labels), result.labels, idx)
    lon, lat = frame.to_lonlat(grid.x0 + cx * grid.cell, grid.y0 + cy * grid.cell)
    rows = [
        {"site": int(i), "lon": float(lo), "lat": float(la), "area_m2": float(c * grid.cell**2)}
        for i, lo, la, c in zip(idx, lon, lat, counts)
    ]
    return sorted(rows, key=lambda r: r["area_m2"])
