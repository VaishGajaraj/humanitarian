"""How far does a clue search narrow a city? Measured on verified event locations.

    python scripts/evaluate.py --events /path/to/events.csv --out results/

Ground truth: the Bellingcat / Centre for Information Resilience "Eyes on Russia" event
table (archived copy in github.com/mauforonda/ukraine, events.csv, through 8 Dec 2022).
Every row is a piece of public footage that their volunteers geolocated.

For each event, the clue kinds within VISIBLE_M of its point are the clues a perfect
analyst could have named. We give the search k of them (up to SUBSETS random choices
of k) and count the candidate sites in the whole city box. This is an upper bound on
what the tool does with a real photo: a real analyst names fewer clues and sometimes
wrong ones, and the map is from December 2026 while the footage is from 2022.

A second measure needs no events: the same count from cells drawn at random across each
city (CELLS_PER_CITY cells that have at least one clue kind near), so cities without a
verified-event table (Khartoum, El Fasher, Nyala, Gaza City) can be compared.

Writes aggregate CSVs and a markdown summary. Event ids appear, coordinates do not.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import random
import statistics
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from geolocate.features import ALL_KINDS, PHYSICAL, SIGNED, LocalFrame, kind_geometries  # noqa: E402
from geolocate.overture import RELEASE, BBox, fetch_area  # noqa: E402
from geolocate.search import Grid, kinds_near, near_masks, search  # noqa: E402

# Fixed before the first run (see README, "Evaluation, as planned").
CELL_M = 50.0
VISIBLE_M = 100.0
SEARCH_M = VISIBLE_M + CELL_M / 2**0.5  # so the true point's cell always qualifies
KS = (1, 2, 3, 4)
SUBSETS = 10
SEED = 2026
CELLS_PER_CITY = 300
EVENT_GROUPS = ("Civilian Infrastructure Damage", "Bombing or Explosion", "Civilian Casualty")

CITIES: dict[str, BBox] = {
    # Ukraine: cities with verified events
    "Kharkiv": BBox(36.10, 49.90, 36.45, 50.10),
    "Kyiv": BBox(30.24, 50.30, 30.83, 50.59),
    "Mykolaiv": BBox(31.90, 46.88, 32.10, 47.03),
    # comparison cities without an event table here
    "Khartoum": BBox(32.40, 15.45, 32.70, 15.75),
    "El Fasher": BBox(25.30, 13.58, 25.40, 13.67),
    "Nyala": BBox(24.84, 12.01, 24.93, 12.08),
    "Gaza City": BBox(34.41, 31.47, 34.50, 31.55),
}
EVENT_CITIES = {"Kharkiv": {"Kharkiv"}, "Kyiv": {"Kyiv"}, "Mykolaiv": {"Mykolaiv"}}
VOCABS = {"physical": PHYSICAL, "all": ALL_KINDS}


def load_events(path: Path) -> dict[str, list[dict]]:
    rows = list(csv.DictReader(open(path, newline="", encoding="utf-8")))
    seen: dict[tuple[str, str], int] = {}
    for r in rows:
        seen[(r["lat"], r["lon"])] = seen.get((r["lat"], r["lon"]), 0) + 1
    out: dict[str, list[dict]] = {c: [] for c in EVENT_CITIES}
    for r in rows:
        if r["country"] != "Ukraine" or not r["event_group"].startswith(EVENT_GROUPS):
            continue
        if seen[(r["lat"], r["lon"])] > 1:  # repeated points may stand for an area
            continue
        if min(len(r["lat"].partition(".")[2]), len(r["lon"].partition(".")[2])) < 5:
            continue  # fewer than 5 decimals: coarser than about 1 m
        for city, names in EVENT_CITIES.items():
            b = CITIES[city]
            lat, lon = float(r["lat"]), float(r["lon"])
            if r["town/city"] in names and b.west <= lon <= b.east and b.south <= lat <= b.north:
                out[city].append({"id": r["entry"], "lat": lat, "lon": lon})
    return out


def sites_for(masks, kinds_seen: list[str], k: int, grid: Grid, cell: int, rng: random.Random):
    """Median candidate-site count over up to SUBSETS k-subsets; also a sanity flag."""
    combos = list(itertools.combinations(sorted(kinds_seen), k))
    rng.shuffle(combos)
    counts, missed = [], 0
    for combo in combos[:SUBSETS]:
        res = search(masks, list(combo), grid)
        if res.site_of(cell, grid) == 0:
            missed += 1
        counts.append(res.n_sites)
    return statistics.median(counts), missed


def summarise(values: list[float]) -> dict:
    if not values:
        return {"n": 0, "median_sites": "", "share_1": "", "share_le10": "", "share_le100": ""}
    a = np.array(values)
    return {
        "n": len(a),
        "median_sites": float(np.median(a)),
        "share_1": round(float(np.mean(a <= 1)), 3),
        "share_le10": round(float(np.mean(a <= 10)), 3),
        "share_le100": round(float(np.mean(a <= 100)), 3),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--events", required=True, type=Path)
    ap.add_argument("--out", default=Path(__file__).resolve().parents[1] / "results", type=Path)
    ap.add_argument("--cache", default=Path(".cache/overture"), type=Path)
    ap.add_argument("--cities", default=",".join(CITIES))
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    events = load_events(a.events)

    narrowing, coverage, per_event = [], [], []
    for city in a.cities.split(","):
        b = CITIES[city]
        frame = LocalFrame(*b.centre)
        grid = Grid.over(frame, b.west, b.south, b.east, b.north, CELL_M)
        tables = fetch_area(b, a.cache)
        geoms = kind_geometries(tables, frame, ALL_KINDS)
        masks = near_masks(geoms, grid, SEARCH_M)
        visible = near_masks(geoms, grid, VISIBLE_M)
        area_km2 = grid.size * CELL_M**2 / 1e6
        print(f"{city}: {area_km2:.0f} km2, {sum(len(g) for g in geoms.values())} clue features", flush=True)

        # coverage: what share of the city has any clue near, per vocabulary
        for vname, vocab in VOCABS.items():
            stack = np.vstack([visible[k] for k in vocab])
            n_kinds = stack.sum(axis=0)
            coverage.append({
                "city": city, "vocab": vname, "area_km2": round(area_km2),
                "share_cells_with_clue": round(float(np.mean(n_kinds > 0)), 3),
                "mean_kinds_per_cell": round(float(n_kinds.mean()), 2),
                "signed_features_per_km2": round(sum(len(geoms[k]) for k in SIGNED) / area_km2, 2),
            })

        samples = []
        rng = random.Random(f"{SEED}-{city}-cells")
        candidates = np.flatnonzero(np.vstack([visible[k] for k in ALL_KINDS]).any(axis=0)).tolist()
        for i in rng.sample(candidates, min(CELLS_PER_CITY, len(candidates))):
            x = grid.x0 + (i % grid.nx) * grid.cell
            y = grid.y0 + (i // grid.nx) * grid.cell
            samples.append(("cell", f"cell{i}", x, y))
        for e in events.get(city, []):
            x, y = frame.to_xy(e["lon"], e["lat"])
            samples.append(("event", e["id"], float(x), float(y)))

        for source in ("event", "cell"):
            pts = [s for s in samples if s[0] == source]
            if not pts:
                continue
            for vname, vocab in VOCABS.items():
                vgeoms = {k: geoms[k] for k in vocab}
                by_k: dict[int, list[float]] = {k: [] for k in KS}
                none_seen, missed_total = 0, 0
                for _, sid, x, y in pts:
                    seen = sorted(kinds_near(vgeoms, x, y, VISIBLE_M))
                    if not seen:
                        none_seen += 1
                    cell = grid.index_of(x, y)
                    rng = random.Random(f"{SEED}-{sid}-{vname}")
                    row = {"city": city, "source": source, "id": sid, "vocab": vname, "kinds_seen": len(seen)}
                    for k in KS:
                        if len(seen) >= k:
                            med, missed = sites_for(masks, seen, k, grid, cell, rng)
                            by_k[k].append(med)
                            missed_total += missed
                            row[f"sites_k{k}"] = med
                    if source == "event":
                        per_event.append(row)
                for k in KS:
                    narrowing.append({
                        "city": city, "source": source, "vocab": vname, "k": k, "points": len(pts),
                        "no_clue_within_100m": none_seen, "too_few_clues": len(pts) - len(by_k[k]),
                        **summarise(by_k[k]), "truth_missed": missed_total if k == KS[0] else "",
                    })
                print(f"  {source}/{vname}: {len(pts)} points, {none_seen} with no clue", flush=True)

    def write(name, rows):
        if not rows:
            return
        keys = list(dict.fromkeys(k for r in rows for k in r))
        with open(a.out / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)

    write("narrowing.csv", narrowing)
    write("coverage.csv", coverage)
    write("per_event.csv", per_event)
    (a.out / "RUN.md").write_text(
        f"Overture release {RELEASE}; cell {CELL_M} m; visible {VISIBLE_M} m; search {SEARCH_M:.1f} m; "
        f"k {KS}; up to {SUBSETS} subsets; seed {SEED}; {CELLS_PER_CITY} cells per city.\n"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
