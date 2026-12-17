"""Search the map for names read off signs in a photo.

Each text line read from the photo (a shop sign, a street plate) is looked up as a name
among Overture places and streets. A cell scores one point for each line with a matching
feature within `radius` metres; the candidates are the cells with the top score. Plan:
results/README.md, section 6.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import shapely
from scipy import ndimage

from .features import LocalFrame, named_geometries
from .names import tokens
from .search import EIGHT, Grid, Result

MIN_WORD = 4


def kept_lines(lines: list[str]) -> list[str]:
    """Lines worth looking up: at least one name word of MIN_WORD or more letters.

    Kind and stop words are already dropped by `tokens`; a line of numbers alone is not
    kept, because a bare number matches too much.
    """
    out = []
    for line in lines:
        words = tokens(line)
        if any(len(w) >= MIN_WORD and not w.isdigit() for w in words):
            out.append(line)
    return out


@dataclass
class SignSearch:
    result: Result
    lines_kept: int
    lines_matched: int
    top_score: int


def sign_search(tables: dict, frame: LocalFrame, grid: Grid, lines: list[str], radius: float) -> SignSearch:
    """Candidate sites near the features named on the most signs."""
    keep = kept_lines(lines)
    score = np.zeros(grid.size, dtype=int)
    matched = 0
    if keep:
        px, py = grid.centres()
        points = shapely.points(px, py)
        for line in keep:
            geoms = named_geometries(tables, frame, line)
            if len(geoms) == 0:
                continue
            matched += 1
            near = np.zeros(grid.size, dtype=bool)
            hit, _ = shapely.STRtree(geoms).query(points, predicate="dwithin", distance=radius)
            near[np.unique(hit)] = True
            score += near
    top = int(score.max()) if score.size else 0
    combined = score >= top if top > 0 else np.zeros(grid.size, dtype=bool)
    labels, n = ndimage.label(combined.reshape(grid.ny, grid.nx), structure=EIGHT)
    return SignSearch(Result(labels=labels, n_sites=int(n), n_cells=int(combined.sum())), len(keep), matched, top)
