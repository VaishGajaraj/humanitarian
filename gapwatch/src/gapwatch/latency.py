"""Days from a dated, located event to the first free image of its place.

Reusable for any event list and any catalogue the ledgers read: give it events (each
with a day and a point) and scenes (each with a day and a footprint), and it returns,
per event, the days to the first scene on or after the event's day whose footprint
holds the point, or None when there is none within the horizon. Only summaries leave
this module; no event, place or coordinate is written out.
"""

from __future__ import annotations

import random
import statistics
from datetime import date


def first_look_days(events, items: list[dict], *, horizon: int = 120) -> list[int | None]:
    """For each event, days to the first scene on or after its day whose footprint holds
    its point, or None if none within ``horizon`` days."""

    from shapely.geometry import Point, shape
    from shapely.strtree import STRtree

    if not items:
        return [None] * len(events)
    shapes = [shape(item["geometry"]) for item in items]
    days = [item["day"] if isinstance(item["day"], date) else date.fromisoformat(str(item["day"])[:10])
            for item in items]
    tree = STRtree(shapes)
    out = []
    for event in events:
        best = None
        for i in tree.query(Point(event.lon, event.lat), predicate="intersects"):
            lag = (days[i] - event.day).days
            if 0 <= lag <= horizon and (best is None or lag < best):
                best = lag
        out.append(best)
    return out


def censored(values: list[int | None], horizon: int = 120) -> list[int]:
    """None (no image within the horizon) becomes horizon + 1, so medians stay defined."""

    return [horizon + 1 if v is None else v for v in values]


def summary(values: list[int | None], horizon: int = 120) -> dict:
    full = sorted(censored(values, horizon))
    if not full:
        return {"events": 0, "median": None, "q1": None, "q3": None, "share_censored": None}
    q = statistics.quantiles(full, n=4, method="inclusive") if len(full) > 1 else [full[0]] * 3
    return {"events": len(full), "median": statistics.median(full), "q1": q[0], "q3": q[2],
            "share_censored": round(sum(v is None or v > horizon for v in values) / len(values), 3)}


def ratio_of_medians(a: list[int], b: list[int], *, resamples: int = 2000, seed: int = 1) -> dict:
    """Median of a over median of b, with a percentile bootstrap interval (each list
    resampled on its own). A zero median in b is moved to 0.5 days, so a same-day image
    does not divide by zero; the note says so."""

    def ratio(x, y):
        return statistics.median(x) / max(statistics.median(y), 0.5)

    rng = random.Random(seed)
    draws = sorted(ratio(rng.choices(a, k=len(a)), rng.choices(b, k=len(b))) for _ in range(resamples))
    return {"ratio": round(ratio(a, b), 3), "low": round(draws[int(0.025 * resamples)], 3),
            "high": round(draws[int(0.975 * resamples) - 1], 3), "resamples": resamples, "seed": seed,
            "note": "a median of 0 days in the denominator is taken as 0.5"}
