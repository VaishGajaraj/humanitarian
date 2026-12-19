"""Second test: search with the clues written in each event's caption, not the map's.

Plan: results/README.md, section 4 (written and committed before the first run).
Writes results/text_clues.csv (one row per event: ids and counts, no coordinates,
no caption text) and results/text_summary.csv.

    python scripts/text_eval.py --events path/to/events.csv
"""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from evaluate import CITIES, EVENT_CITIES, load_events  # noqa: E402
from geolocate.features import ALL_KINDS, LocalFrame, kind_geometries, named_geometries  # noqa: E402
from geolocate.overture import RELEASE, fetch_area  # noqa: E402
from geolocate.search import Grid, near_masks, search  # noqa: E402
from geolocate.textclues import parse  # noqa: E402

CELL_M = 50.0
NEAR_M = 150.0
SEARCH_M = NEAR_M + CELL_M / 2**0.5  # cell centres sit up to CELL_M/sqrt(2) from the true point
MODES = ("kinds", "names", "both")


def run(masks: dict, labels: list[str], grid: Grid, cell: int | None, min_match: int | None):
    res = search(masks, labels, grid, min_match)
    return res.site_of(cell, grid) > 0, res.n_sites


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", required=True, type=Path)
    ap.add_argument("--out", default=Path(__file__).resolve().parents[1] / "results", type=Path)
    ap.add_argument("--cache", default=Path(".cache/overture"), type=Path)
    a = ap.parse_args()
    events = load_events(a.events)
    captions = {r["entry"]: r["brief description"] for r in csv.DictReader(open(a.events, newline="", encoding="utf-8"))}

    rows = []
    for city in EVENT_CITIES:
        b = CITIES[city]
        frame = LocalFrame(*b.centre)
        grid = Grid.over(frame, b.west, b.south, b.east, b.north, CELL_M)
        tables = fetch_area(b, a.cache)
        kind_masks = near_masks(kind_geometries(tables, frame, ALL_KINDS), grid, SEARCH_M)
        name_masks: dict[tuple[str, str | None], np.ndarray] = {}
        for e in events[city]:
            clues = parse(captions[e["id"]])
            for n in clues.names:
                if n not in name_masks:
                    g = named_geometries(tables, frame, n[0], n[1])
                    name_masks[n] = near_masks({"x": g}, grid, SEARCH_M)["x"]
            x, y = frame.to_xy(e["lon"], e["lat"])
            cell = grid.index_of(float(x), float(y))
            masks = {**{k: kind_masks[k] for k in clues.kinds}, **{f"name:{n}": name_masks[n] for n in clues.names}}
            by_mode = {
                "kinds": list(clues.kinds),
                "names": [f"name:{n}" for n in clues.names],
                "both": list(masks),
            }
            row = {"city": city, "id": e["id"], "n_kinds": len(clues.kinds), "n_names": len(clues.names),
                   "names_on_map": sum(bool(name_masks[n].any()) for n in clues.names)}
            for mode, labels in by_mode.items():
                if not labels:
                    continue
                found, sites = run(masks, labels, grid, cell, None)
                row[f"{mode}_found"], row[f"{mode}_sites"] = int(found), sites
                if len(labels) >= 2:
                    found, sites = run(masks, labels, grid, cell, len(labels) - 1)
                    row[f"{mode}_found_relaxed"], row[f"{mode}_sites_relaxed"] = int(found), sites
            rows.append(row)
        print(f"{city}: {len(events[city])} events", flush=True)

    summary = []
    for city in [*EVENT_CITIES, "all"]:
        rs = [r for r in rows if city == "all" or r["city"] == city]
        for mode in MODES:
            for relaxed in ("", "_relaxed"):
                key = f"{mode}_found{relaxed}"
                have = [r for r in rs if key in r]
                if not have:
                    continue
                found = [r for r in have if r[key]]
                sites = [r[f"{mode}_sites{relaxed}"] for r in found]
                summary.append({
                    "city": city, "clues": mode, "rule": "n-1 of n" if relaxed else "all",
                    "events": len(rs), "with_clues": len(have),
                    "share_with_clues": round(len(have) / len(rs), 3),
                    "found": len(found), "share_found": round(len(found) / len(have), 3),
                    "median_sites_when_found": statistics.median(sites) if sites else "",
                    "found_within_10_sites": sum(s <= 10 for s in sites),
                    "share_of_all_events_found_within_10": round(sum(s <= 10 for s in sites) / len(rs), 3),
                })

    a.out.mkdir(parents=True, exist_ok=True)
    for name, data in (("text_clues.csv", rows), ("text_summary.csv", summary)):
        keys = list(dict.fromkeys(k for r in data for k in r))
        with open(a.out / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            w.writerows(data)
    (a.out / "TEXT_RUN.md").write_text(f"Overture release {RELEASE}; cell {CELL_M} m; near {NEAR_M} m; search {SEARCH_M:.0f} m; captions from the events table.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
