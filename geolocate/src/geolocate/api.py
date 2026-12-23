"""One object for other projects in this repo: open map features for an area, by clue.

    from geolocate import OpenMap, parse
    m = OpenMap.fetch(west, south, east, north)        # Overture, cached locally
    m.kinds_near(lon, lat, 150)                         # {"school", "tram", ...}
    m.distance(lon, lat, "bridge")                      # metres to the nearest bridge
    m.distance(lon, lat, name="Volodymyrska Street")    # metres to a named street or place
    m.search(["tram", "school"], names=["Nikolsky"], radius=150)

Anything that needs "what is on the map near this point" or "where in this area do
these things occur together" can use it: checking a claimed location, labelling
event points with what is around them, or turning a written report into a short list
of places. It reads only open map data and works on places and events, not people.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import shapely

from .features import ALL_KINDS, LocalFrame, kind_geometries, named_geometries
from .overture import BBox, fetch_area
from .search import Grid, near_masks, search, site_table
from .textclues import parse


def name_kind(name: str) -> str | None:
    """The clue kind a numbered name belongs to ("School No. 42" -> "school"), else None.

    A bare number matches far too much, so `named_geometries` finds a numbered name only
    when it is told which kind of place to look among."""
    return next((k for n, k in parse(name).names if n.isdigit() and k), None)


@dataclass
class OpenMap:
    bbox: BBox
    tables: dict
    frame: LocalFrame = field(init=False)
    _kinds: dict[str, np.ndarray] = field(init=False, default_factory=dict)

    def __post_init__(self):
        self.frame = LocalFrame(*self.bbox.centre)

    @classmethod
    def fetch(cls, west: float, south: float, east: float, north: float, cache: str | Path = ".cache/overture") -> OpenMap:
        bbox = BBox(west, south, east, north)
        return cls(bbox, fetch_area(bbox, Path(cache)))

    def geometries(self, kind: str | None = None, name: str | None = None, kind_of_name: str | None = None) -> np.ndarray:
        """Features (local metres) of one clue kind, or matching one name."""
        if name is not None:
            return named_geometries(self.tables, self.frame, name, kind_of_name or name_kind(name))
        if kind not in ALL_KINDS:
            raise KeyError(f"unknown clue kind {kind!r}; see geolocate.ALL_KINDS")
        if kind not in self._kinds:
            self._kinds[kind] = kind_geometries(self.tables, self.frame, {kind: ALL_KINDS[kind]})[kind]
        return self._kinds[kind]

    def distance(self, lon: float, lat: float, kind: str | None = None, name: str | None = None) -> float:
        """Metres from (lon, lat) to the nearest feature; nan if none is mapped in the area."""
        g = self.geometries(kind, name)
        if not len(g):
            return float("nan")
        x, y = self.frame.to_xy(lon, lat)
        return float(np.min(shapely.distance(g, shapely.Point(float(x), float(y)))))

    def kinds_near(self, lon: float, lat: float, radius: float, kinds: list[str] | None = None) -> set[str]:
        """Clue kinds with a feature within `radius` metres of (lon, lat)."""
        return {k for k in (kinds or ALL_KINDS) if self.distance(lon, lat, k) <= radius}

    def search(
        self,
        kinds: list[str] = (),
        names: list[str] = (),
        radius: float = 100.0,
        cell: float = 50.0,
        min_match: int | None = None,
    ) -> list[dict]:
        """Candidate sites (lon, lat, area) where the clues occur together, smallest first."""
        geoms = {k: self.geometries(k) for k in kinds}
        for n in names:
            geoms[f"name:{n}"] = self.geometries(name=n)
        b = self.bbox
        grid = Grid.over(self.frame, b.west, b.south, b.east, b.north, cell)
        result = search(near_masks(geoms, grid, radius), list(geoms), grid, min_match)
        return site_table(result, grid, self.frame)
