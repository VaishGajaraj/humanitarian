"""Counting looks per grid cell and summarising them."""

from __future__ import annotations

import math
import statistics


def looks_per_cell(items: list[dict], cells: list, margin_km: float = 0.0) -> list[int]:
    """For each cell, the number of distinct passes (radar) or distinct clear days
    (optical) whose footprint covers the cell's centre. Using the centre, not any
    touch, stops a swath that grazes a cell's edge from counting as a look at it.

    `margin_km` tests how much the answer rests on where an archive drew a scene's
    edge (critique 39): positive counts a footprint that comes within that distance of
    the centre, negative counts one only if the centre lies at least that far inside."""

    from shapely.geometry import shape
    from shapely.strtree import STRtree

    if not items:
        return [0] * len(cells)
    shapes = [shape(item["geometry"]) for item in items]
    tree = STRtree(shapes)
    counts = []
    for cell in cells:
        centre = cell.centroid
        if not margin_km:
            hits = tree.query(centre, predicate="intersects")
        else:
            reach = abs(margin_km) / KM_PER_DEGREE_LAT / max(math.cos(math.radians(centre.y)), 0.05)
            hits = [i for i in tree.query(centre.buffer(reach)) if _within_margin(shapes[i], centre, margin_km)]
        counts.append(len({items[i]["pass"] for i in hits}))
    return counts


KM_PER_DEGREE_LAT = 110.57


def _within_margin(footprint, point, margin_km: float) -> bool:
    """Whether a footprint counts at the given margin, measured in km in a local
    flat projection around the point (longitude scaled by the cosine of latitude)."""

    from shapely.affinity import affine_transform

    kx = KM_PER_DEGREE_LAT * max(math.cos(math.radians(point.y)), 0.05)
    matrix = [kx, 0, 0, KM_PER_DEGREE_LAT, -kx * point.x, -KM_PER_DEGREE_LAT * point.y]
    local = affine_transform(footprint, matrix)
    origin = affine_transform(point, matrix)  # the point itself, now at the projection's centre
    if margin_km > 0:
        return local.distance(origin) <= margin_km
    return local.contains(origin) and local.boundary.distance(origin) >= -margin_km


def summarise(counts: list[int], *, minimum: int) -> dict:
    if not counts:
        return {"cells": 0, "median": None, "share_below_minimum": None, "minimum": minimum}
    return {
        "cells": len(counts),
        "median": statistics.median(counts),
        "share_with_none": round(sum(c == 0 for c in counts) / len(counts), 3),
        "share_below_minimum": round(sum(c < minimum for c in counts) / len(counts), 3),
        "minimum": minimum,
    }
