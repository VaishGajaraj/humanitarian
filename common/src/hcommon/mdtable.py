"""Read a pipe table out of a Markdown document, so a result already written up in a
committed report can be charted without copying its numbers into a second file.

A table is found by the text of the heading above it (the first table after that
heading). Cells come back as stripped strings; header names are kept as written.
"""

from __future__ import annotations

import re

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def _cells(line: str) -> list[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [c.strip() for c in body.split("|")]


def _is_rule(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c) for c in cells)


def table_after(text: str, heading: str) -> list[dict]:
    """Rows of the first pipe table under the heading whose text equals ``heading``.

    Raises KeyError when there is no such heading or no table under it before the next
    heading of the same or a higher level, and ValueError when a row has the wrong
    number of cells."""

    lines = text.splitlines()
    start = level = None
    for i, line in enumerate(lines):
        m = HEADING.match(line)
        if m and m.group(2) == heading:
            start, level = i + 1, len(m.group(1))
            break
    if start is None:
        raise KeyError(f"no heading {heading!r}")
    for i in range(start, len(lines) - 1):
        m = HEADING.match(lines[i])
        if m and len(m.group(1)) <= level:
            break
        if lines[i].lstrip().startswith("|") and _is_rule(_cells(lines[i + 1])):
            header = _cells(lines[i])
            rows = []
            for line in lines[i + 2:]:
                if not line.lstrip().startswith("|"):
                    break
                cells = _cells(line)
                if len(cells) != len(header):
                    raise ValueError(f"row has {len(cells)} cells, header has {len(header)}: {line.strip()}")
                rows.append(dict(zip(header, cells)))
            return rows
    raise KeyError(f"no table under {heading!r}")
