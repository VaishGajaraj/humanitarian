"""Counting looks per grid cell and summarising them."""

from __future__ import annotations

import statistics


def looks_per_cell(items: list[dict], cells: list) -> list[int]:
    """For each cell, the number of distinct passes (radar) or distinct clear days
    (optical) whose footprint covers the cell's centre. Using the centre, not any
    touch, stops a swath that grazes a cell's edge from counting as a look at it."""

    from shapely.geometry import shape
    from shapely.strtree import STRtree

    if not items:
        return [0] * len(cells)
    shapes = [shape(item["geometry"]) for item in items]
    tree = STRtree(shapes)
    counts = []
    for cell in cells:
        hits = tree.query(cell.centroid, predicate="intersects")
        counts.append(len({items[i]["pass"] for i in hits}))
    return counts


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
