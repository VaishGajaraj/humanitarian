"""Turn Overture rows into clue kinds an analyst could recognise in a photo or video.

A clue kind is something a viewer can name from footage: a railway, a tram line, a
river, a bridge, a power line, a cemetery, a petrol station, a place of worship. Each
kind is a rule on one Overture layer. Two groups:

- PHYSICAL: structures and land use that look the same whatever the signs say.
- SIGNED: places a viewer usually knows from a sign, a logo or a building type.

Geometry is moved to a flat local frame in metres around the area's centre
(equirectangular; under 0.5% error across a 30 km city box), which is all a
100 to 150 m distance test needs.
"""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import shapely

from .names import all_names, matches, tokens

Row = dict
Rule = tuple[str, Callable[[Row], bool]]

_WATER_SKIP = {"swimming_pool", "wastewater", "drain", "ditch", "spring", "hot_spring", "fountain"}


def _seg(classes: set[str], subtype: str | None = None) -> Callable[[Row], bool]:
    return lambda r: r.get("class") in classes and (subtype is None or r.get("subtype") == subtype)


def _cls(classes: set[str]) -> Callable[[Row], bool]:
    return lambda r: r.get("class") in classes


def _place(terms: set[str]) -> Callable[[Row], bool]:
    def rule(r: Row) -> bool:
        tax = r.get("taxonomy") or {}
        hier = set(tax.get("hierarchy") or [])
        if tax.get("primary"):
            hier.add(tax["primary"])
        return bool(hier & terms)

    return rule


PHYSICAL: dict[str, Rule] = {
    "railway": ("segment", _seg({"standard_gauge", "narrow_gauge"}, "rail")),
    "tram": ("segment", _seg({"tram"}, "rail")),
    "major_road": ("segment", _seg({"motorway", "trunk", "primary"}, "road")),
    "secondary_road": ("segment", _seg({"secondary"}, "road")),
    "water_body": ("water", lambda r: r.get("class") not in _WATER_SKIP),
    "bridge": ("infrastructure", _cls({"bridge"})),
    "power_line": ("infrastructure", _cls({"power_line", "power_tower", "minor_line"})),
    "substation": ("infrastructure", _cls({"substation"})),
    "comm_tower": ("infrastructure", lambda r: r.get("subtype") == "communication"),
    "cemetery": ("land_use", _cls({"cemetery", "grave_yard"})),
    "sports_pitch": ("land_use", _cls({"pitch", "track", "stadium"})),
    "playground": ("land_use", _cls({"playground"})),
    "garage_rows": ("land_use", _cls({"garages"})),
    "industrial": ("land_use", _cls({"industrial"})),
    "park": ("land_use", _cls({"park"})),
}

SIGNED: dict[str, Rule] = {
    "fuel_station": ("place", _place({"gas_station", "fueling_station"})),
    "place_of_worship": ("place", _place({"place_of_worship"})),
    "school": ("place", _place({"school", "preschool"})),
    "hospital": ("place", _place({"hospital"})),
    "pharmacy": ("place", _place({"pharmacy"})),
    "supermarket": ("place", _place({"grocery_store", "supermarket"})),
    "bank": ("place", _place({"bank", "bank_or_credit_union"})),
    "hotel": ("place", _place({"hotel"})),
    "shopping_mall": ("place", _place({"shopping_mall"})),
    "station": ("place", _place({"train_station", "bus_station", "metro_station"})),
    "monument": ("place", _place({"monument"})),
    "university": ("place", _place({"college_university"})),
    "post_office": ("place", _place({"post_office"})),
    "market": ("place", _place({"farmers_market", "market", "flea_market", "public_market"})),
    "government": ("place", _place({"government_office", "town_hall", "community_and_government"})),
    "police_station": ("place", _place({"police_station"})),
    "museum": ("place", _place({"museum"})),
    "theatre": ("place", _place({"theatre_venue", "theatre"})),
}

ALL_KINDS: dict[str, Rule] = {**PHYSICAL, **SIGNED}

# Overture marks each place with a 0-1 confidence that it exists. Below 0.5 the
# places are often stale or duplicated, so they are left out of every clue.
MIN_PLACE_CONFIDENCE = 0.5


class LocalFrame:
    """Flat metres around (lon0, lat0)."""

    def __init__(self, lon0: float, lat0: float):
        self.lon0, self.lat0 = lon0, lat0
        self.kx = 111_320.0 * math.cos(math.radians(lat0))
        self.ky = 110_540.0

    def to_xy(self, lon, lat):
        return (np.asarray(lon) - self.lon0) * self.kx, (np.asarray(lat) - self.lat0) * self.ky

    def to_lonlat(self, x, y):
        return np.asarray(x) / self.kx + self.lon0, np.asarray(y) / self.ky + self.lat0

    def geom(self, g):
        return shapely.transform(g, lambda c: np.column_stack(self.to_xy(c[:, 0], c[:, 1])))


def kind_geometries(tables: dict, frame: LocalFrame, kinds: dict[str, Rule] = ALL_KINDS) -> dict[str, np.ndarray]:
    """Geometries (local metres) of every clue kind found in the area's tables."""
    rows_by_layer: dict[str, list[Row]] = {}
    geoms_by_layer: dict[str, np.ndarray] = {}
    for layer in {layer for layer, _ in kinds.values()}:
        table = tables.get(layer)
        if table is None or table.num_rows == 0:
            rows_by_layer[layer], geoms_by_layer[layer] = [], np.array([], dtype=object)
            continue
        cols = [c for c in table.column_names if c != "geometry"]
        rows_by_layer[layer] = table.select(cols).to_pylist()
        geoms_by_layer[layer] = shapely.from_wkb(table.column("geometry").to_numpy(zero_copy_only=False))
    out: dict[str, np.ndarray] = {}
    for kind, (layer, rule) in kinds.items():
        rows, geoms = rows_by_layer[layer], geoms_by_layer[layer]
        keep = [
            i
            for i, r in enumerate(rows)
            if rule(r) and (layer != "place" or (r.get("confidence") or 0) >= MIN_PLACE_CONFIDENCE)
        ]
        out[kind] = frame.geom(geoms[keep]) if keep else np.array([], dtype=object)
    return out


_TOKEN_CACHE: dict[int, tuple[object, list[list[list[str]]]]] = {}


def _name_tokens(table) -> list[list[list[str]]]:
    """Name words of every spelling of every row, computed once per table."""
    hit = _TOKEN_CACHE.get(id(table))
    if hit is None or hit[0] is not table:
        rows = [[tokens(v) for v in all_names(n)] for n in table.column("names").to_pylist()]
        hit = _TOKEN_CACHE[id(table)] = (table, rows)
    return hit[1]


def named_geometries(
    tables: dict, frame: LocalFrame, query: str, kind: str | None = None, layers: tuple[str, ...] = ("place", "segment")
) -> np.ndarray:
    """Geometries (local metres) of places and streets whose name matches `query`.

    `query` is a name as read in footage or a caption, such as a shop sign or a street
    name ("Volodymyrska Street", "Nikolsky"). Kind words like "street" or "school"
    are dropped; numbers must match exactly. A name that is only a number ("School
    No. 42") is searched among places of `kind` alone, because a bare number matches
    too much.
    """
    q = tokens(query)
    if not q:
        return np.array([], dtype=object)
    number_only = all(t.isdigit() for t in q)
    if number_only and not (kind and ALL_KINDS[kind][0] == "place"):
        return np.array([], dtype=object)
    found = []
    for layer in layers:
        if number_only and layer != "place":
            continue
        table = tables.get(layer)
        if table is None or table.num_rows == 0 or "names" not in table.column_names:
            continue
        names = _name_tokens(table)
        conf = table.column("confidence").to_pylist() if "confidence" in table.column_names else None
        rows = table.select([c for c in table.column_names if c != "geometry"]).to_pylist() if number_only else None
        keep = [
            i
            for i, n in enumerate(names)
            if n
            and (not number_only or ALL_KINDS[kind][1](rows[i]))
            and (conf is None or (conf[i] or 0) >= MIN_PLACE_CONFIDENCE)
            and any(matches(q, t) for t in n)
        ]
        if keep:
            geoms = shapely.from_wkb(table.column("geometry").take(keep).to_numpy(zero_copy_only=False))
            found.append(frame.geom(geoms))
    return np.concatenate(found) if found else np.array([], dtype=object)
