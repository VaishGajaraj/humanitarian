"""Guardrails that keep this project's public outputs safe.

Two rules are enforced in code rather than left to memory:

1. No precise locations in anything public. Public records may name a state or a
   locality, never coordinates, bounding boxes or geometries. Precise areas of
   interest live only in the git-ignored ``local/`` folder.
2. Every claim carries a label: confirmed, likely or unverified.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import Enum


class ClaimLabel(str, Enum):
    """How sure we are about a statement, and why."""

    CONFIRMED = "confirmed"  # read in a primary source, or measured directly
    LIKELY = "likely"  # strong inference from several sources
    UNVERIFIED = "unverified"  # not checked at the source

    @classmethod
    def parse(cls, value: str) -> "ClaimLabel":
        try:
            return cls(value.strip().lower())
        except ValueError as exc:
            allowed = ", ".join(label.value for label in cls)
            raise ValueError(f"claim label must be one of: {allowed}; got {value!r}") from exc


# Field names that hold location detail finer than a locality.
FORBIDDEN_KEYS = frozenset(
    {
        "lat",
        "latitude",
        "lon",
        "lng",
        "long",
        "longitude",
        "coords",
        "coordinates",
        "geometry",
        "geom",
        "wkt",
        "bbox",
        "bounds",
        "centroid",
        "point",
        "polygon",
        "mgrs",
        "plus_code",
    }
)

# A pair of decimal degrees with two or more decimals, e.g. "13.63, 25.35".
# Two decimals is roughly 1 km, which is enough to find a village.
# The two numbers may be split by a comma, semicolon, slash or any run of spaces or tabs.
_COORD_PAIR = re.compile(
    r"(?<![\w.])([-+]?\d{1,3}\.\d{2,})(?:\s*[,;/]\s*|\s+)([-+]?\d{1,3}\.\d{2,})(?![\w.])"
)
# One coordinate under its own name, as in pretty-printed JSON ("lat": 13.63) or YAML.
_KEYED_COORD = re.compile(
    r"(?<![\w])[\"']?(?:lat|latitude|lon|lng|long|longitude)[\"']?\s*[:=]\s*[\"']?[-+]?\d{1,3}\.\d{2,}",
    re.I,
)


def _is_plausible_pair(match: re.Match[str]) -> bool:
    """Keep only pairs that could be a place on land.

    Pairs where both numbers are below 1 (model parameters, probabilities) sit in the
    open ocean off West Africa, so they are ignored rather than flagged.
    """

    a, b = (abs(float(group)) for group in match.groups())
    if max(a, b) < 1.0:
        return False
    return min(a, b) <= 90.0 and max(a, b) <= 180.0
# Decimal degrees with compass letters, "12.34 N, 23.45 E" or "N12.34 E23.45", with or
# without a degree sign; and "lat 12.34 lon 23.45" with a space in place of a colon (both
# names are needed: "row at lat 12.34" alone gives a band, not a place).
_COMPASS = r"(?:\d{1,3}\.\d{2,}\s*°?\s*[NSEW]\b|\b[NSEW]\s*\d{1,3}\.\d{2,}\s*°?)"
_COMPASS_PAIR = re.compile(rf"{_COMPASS}[\s,;/]*(?:and\s+)?{_COMPASS}")
_NAMED_WITH_SPACE = re.compile(
    r"\blat(?:itude)?\s+[-+]?\d{1,3}\.\d{2,}.{0,20}\blon(?:gitude)?\s+[-+]?\d{1,3}\.\d{2,}"
    r"|\blon(?:gitude)?\s+[-+]?\d{1,3}\.\d{2,}.{0,20}\blat(?:itude)?\s+[-+]?\d{1,3}\.\d{2,}", re.I)
# Degrees-minutes-seconds such as 13°37'12"N.
_DMS = re.compile(r"\d{1,3}\s*°\s*\d{1,2}\s*['′]\s*(\d{1,2}(\.\d+)?\s*[\"″])?\s*[NSEW]")
# WKT and GeoJSON geometry markers.
_GEOMETRY = re.compile(
    r"\b(POINT|POLYGON|MULTIPOLYGON|LINESTRING)\s*\(\s*\(*\s*[-+]?\d|\"coordinates\"\s*:|<coordinates>", re.I
)
# Google Maps style links carry coordinates in the URL.
_MAP_LINK = re.compile(r"@[-+]?\d{1,3}\.\d{3,},[-+]?\d{1,3}\.\d{3,}")


@dataclass(frozen=True)
class Finding:
    """One place where text looks like it carries a precise location."""

    line: int
    kind: str
    excerpt: str


class UnsafeOutputError(ValueError):
    """Raised when a record meant for a public output carries location detail."""


def scan_text(text: str) -> list[Finding]:
    """Return every line that looks like it holds coordinates or a geometry.

    The excerpt is masked, so a report of the finding does not itself leak the
    location it found.
    """

    findings: list[Finding] = []
    for number, line in enumerate(text.splitlines(), start=1):
        if any(_is_plausible_pair(match) for match in _COORD_PAIR.finditer(line)):
            findings.append(Finding(number, "coordinate pair", _mask(line)))
        for kind, pattern in (
            ("named coordinate", _KEYED_COORD),
            ("named coordinate", _NAMED_WITH_SPACE),
            ("coordinate pair", _COMPASS_PAIR),
            ("degrees-minutes-seconds", _DMS),
            ("geometry", _GEOMETRY),
            ("map link", _MAP_LINK),
        ):
            if pattern.search(line):
                findings.append(Finding(number, kind, _mask(line)))
    return findings


def _mask(line: str) -> str:
    masked = re.sub(r"\d", "#", line.strip())
    return masked[:80]


def assert_public_safe(record: Mapping[str, object], *, path: str = "record") -> None:
    """Raise UnsafeOutputError if a record would leak a precise location.

    Checks key names recursively and scans every string value.
    """

    for key, value in record.items():
        where = f"{path}.{key}"
        if str(key).strip().lower() in FORBIDDEN_KEYS:
            raise UnsafeOutputError(f"{where}: field name suggests a precise location")
        _check_value(value, where)


def _two_places(number: float) -> bool:
    """A number given to two or more decimal places (about 1 km in degrees)."""
    text = repr(float(number))
    return "." in text and len(text.split(".")[1].rstrip("0")) >= 2


def _looks_like_position(a: object, b: object) -> bool:
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (a, b)):
        return False
    x, y = abs(float(a)), abs(float(b))
    return (max(x, y) >= 1.0 and min(x, y) <= 90.0 and max(x, y) <= 180.0
            and _two_places(a) and _two_places(b))


def _check_value(value: object, where: str) -> None:
    if isinstance(value, Mapping):
        if _looks_like_position(value.get("x"), value.get("y")):
            raise UnsafeOutputError(f"{where}: x and y look like a position")
        assert_public_safe(value, path=where)
    elif isinstance(value, str):
        if scan_text(value):
            raise UnsafeOutputError(f"{where}: text looks like it holds coordinates")
    elif isinstance(value, Iterable) and not isinstance(value, (bytes, bytearray)):
        items = list(value)
        if len(items) == 2 and _looks_like_position(*items):
            raise UnsafeOutputError(f"{where}: a pair of numbers that looks like a position")
        for index, item in enumerate(items):
            _check_value(item, f"{where}[{index}]")


def public_wording(detected: bool, label: ClaimLabel) -> str:
    """Standard wording for a radar result.

    Radar sees surface change. It cannot say who caused it or why, so public text
    never says more than that.
    """

    if not detected:
        return f"no radar change detected ({label.value})"
    return f"radar change consistent with destruction detected ({label.value}); cause not determined"
