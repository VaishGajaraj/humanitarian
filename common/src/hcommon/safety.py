"""Guards for anything written to a public folder.

The repository publishes aggregates and methods, never shapes, coordinates or the
positions of people and places. ``assert_no_shapes`` refuses a record that carries
one under a known key; ``assert_no_coordinates_in_text`` refuses text that looks like
a coordinate pair.
"""

from __future__ import annotations

import re

FORBIDDEN_KEYS = {"geometry", "coordinates", "bbox", "lat", "lon", "latitude", "longitude", "cells_geojson"}

# Two decimal numbers that look like a latitude and longitude written together, in either
# order (so either one may have three digits before the point).
_PAIR = re.compile(r"(?<![\d.])-?\d{1,3}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}(?![\d.])")


def assert_no_shapes(value, path: str = "report") -> None:
    if isinstance(value, dict):
        for key, inner in value.items():
            if str(key).lower() in FORBIDDEN_KEYS:
                raise ValueError(f"{path}.{key} would put a shape or coordinate in the report")
            assert_no_shapes(inner, f"{path}.{key}")
    elif isinstance(value, (list, tuple)):
        for index, inner in enumerate(value):
            assert_no_shapes(inner, f"{path}[{index}]")


def assert_no_coordinates_in_text(text: str, where: str = "text") -> None:
    match = _PAIR.search(text)
    if match:
        raise ValueError(f"{where} holds what looks like a coordinate pair: {match.group(0)!r}")
