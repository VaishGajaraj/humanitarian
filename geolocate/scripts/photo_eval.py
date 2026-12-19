"""Third test: search with clue kinds read from photos by an open image model.

Plan: results/README.md, section 5 (written and committed before the first run).
Three steps, so the map work and the model work can run apart:

    python scripts/photo_eval.py sample --osv-csv test.csv --zips DIR --work WORK
    python scripts/photo_eval.py read   --work WORK      # needs torch, transformers, pillow
    python scripts/photo_eval.py score  --work WORK

`sample` draws the photos and fetches the map, `read` runs the image models, `score`
searches and writes results/photo_clues.csv, photo_summary.csv and PHOTO_RUN.md (group
numbers and counts only: no photo ids, file names or coordinates). WORK holds the
photos' places and is kept out of the repository.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
import zipfile
from pathlib import Path

import numpy as np
import shapely

from geolocate.features import ALL_KINDS, LocalFrame, kind_geometries
from geolocate.overture import RELEASE, BBox, fetch_area
from geolocate.search import Grid, near_masks, search

SEED = 2026
COUNTRIES = {
    "UA": "Ukraine", "RU": "Russia", "BY": "Belarus", "PL": "Poland", "MD": "Moldova",
    "RO": "Romania", "LT": "Lithuania", "LV": "Latvia", "EE": "Estonia", "SK": "Slovakia",
    "CZ": "Czechia", "HU": "Hungary", "BG": "Bulgaria", "RS": "Serbia", "GE": "Georgia",
    "AM": "Armenia", "KZ": "Kazakhstan",
}
N_GROUPS, PER_GROUP, MAX_PER_COUNTRY, N_CAL = 40, 5, 12, 300
HALF_BOX_M, SHIFT_M, EDGE_M = 6000.0, 1500.0, 200.0
CELL_M, NEAR_M = 50.0, 150.0
# A cell counts when a feature lies within NEAR_M of its centre, but the photo's own point
# can sit up to CELL_M/sqrt(2) from that centre. Search that much wider, as evaluate.py
# does, so a kind within NEAR_M of the true point always leaves the true cell a candidate.
SEARCH_M = NEAR_M + CELL_M / 2**0.5
Z, TOP = 1.5, 3
KINDS = list(ALL_KINDS)


def _box(lon: float, lat: float, half: float) -> BBox:
    lons, lats = LocalFrame(lon, lat).to_lonlat(np.array([-half, half]), np.array([-half, half]))
    return BBox(float(lons[0]), float(lats[0]), float(lons[1]), float(lats[1]))


def cmd_sample(a) -> int:
    import pandas as pd

    rng = np.random.default_rng(SEED)
    d = pd.read_csv(a.osv_csv, usecols=["id", "latitude", "longitude", "country", "city"], dtype={"id": str})
    d = d[d.country.isin(COUNTRIES)].reset_index(drop=True)
    sizes = d.groupby(["country", "city"]).size()
    groups = [g for g, n in sizes.items() if n >= PER_GROUP]
    order = rng.permutation(len(groups))
    chosen, per_country = [], {}
    for i in order:
        c, city = groups[i]
        if per_country.get(c, 0) >= MAX_PER_COUNTRY:
            continue
        chosen.append((c, city))
        per_country[c] = per_country.get(c, 0) + 1
        if len(chosen) == N_GROUPS:
            break
    test = []
    for gi, (c, city) in enumerate(chosen):
        rows = d[(d.country == c) & (d.city == city)]
        pick = rng.choice(len(rows), PER_GROUP, replace=False)
        for r in rows.iloc[sorted(pick)].itertuples():
            test.append({"group": gi, "country": c, "id": r.id, "lon": r.longitude, "lat": r.latitude})
    in_groups = d.set_index(["country", "city"]).index.isin(chosen)
    rest = d[~in_groups]
    cal = rest.iloc[rng.choice(len(rest), N_CAL, replace=False)]
    calibration = [{"country": r.country, "id": r.id} for r in cal.itertuples()]

    boxes = []
    for gi in range(len(chosen)):
        pts = [t for t in test if t["group"] == gi]
        lon0, lat0 = float(np.mean([p["lon"] for p in pts])), float(np.mean([p["lat"] for p in pts]))
        dx, dy = rng.uniform(-SHIFT_M, SHIFT_M, 2)
        f = LocalFrame(lon0, lat0)
        clon, clat = f.to_lonlat(dx, dy)
        boxes.append(_box(float(clon), float(clat), HALF_BOX_M))

    # Find each photo inside the dataset's zip files.
    want = {t["id"] for t in test} | {c["id"] for c in calibration}
    where = {}
    for z in sorted(Path(a.zips).glob("*.zip")):
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                stem = Path(n).stem
                if stem in want:
                    where[stem] = (z.name, n)
    missing = want - set(where)
    if missing:
        print(f"{len(missing)} photos not found in the zips", file=sys.stderr)
        return 1
    img_dir = Path(a.work) / "img"
    img_dir.mkdir(parents=True, exist_ok=True)
    for i, (zname, member) in where.items():
        out = img_dir / f"{i}.jpg"
        if not out.exists():
            with zipfile.ZipFile(Path(a.zips) / zname) as zf:
                out.write_bytes(zf.read(member))

    # Map: kinds near each true point, kinds anywhere in the box, and cell masks.
    dropped = 0
    for gi, b in enumerate(boxes):
        tables = fetch_area(b, Path(a.cache))
        frame = LocalFrame(*b.centre)
        geoms = kind_geometries(tables, frame, ALL_KINDS)
        grid = Grid.over(frame, b.west, b.south, b.east, b.north, CELL_M)
        mask_file = Path(a.work) / f"masks_{gi}_{SEARCH_M:.0f}m.npz"
        if not mask_file.exists():  # same box, same map release, same radius: same masks
            np.savez_compressed(mask_file, **near_masks(geoms, grid, SEARCH_M))
        for t in (t for t in test if t["group"] == gi):
            x, y = frame.to_xy(t["lon"], t["lat"])
            inside = abs(x) <= HALF_BOX_M - EDGE_M and abs(y) <= HALF_BOX_M - EDGE_M
            t["kept"] = bool(inside)
            if not inside:
                dropped += 1
                continue
            t["cell"] = grid.index_of(float(x), float(y))
            p = shapely.Point(float(x), float(y))
            t["map_kinds"] = [k for k in KINDS if len(geoms[k]) and float(np.min(shapely.distance(geoms[k], p))) <= NEAR_M]
        print(f"group {gi}: box fetched", flush=True)
    box_kinds = [[k for k in KINDS if np.load(Path(a.work) / f"masks_{gi}_{SEARCH_M:.0f}m.npz")[k].any()] for gi in range(len(boxes))]
    json.dump(
        {"test": test, "calibration": calibration, "boxes": [[b.west, b.south, b.east, b.north] for b in boxes], "box_kinds": box_kinds,
         "dropped": dropped, "per_country": per_country},
        open(Path(a.work) / "sample.json", "w"),
    )
    print(f"{len(test)} test photos ({dropped} outside their box), {len(calibration)} calibration photos")
    return 0


def cmd_read(a) -> int:
    from geolocate.imageclues import Calibration, ClipReader

    work = Path(a.work)
    s = json.load(open(work / "sample.json"))
    test = [t for t in s["test"] if t["kept"]]
    img = lambda i: work / "img" / f"{i}.jpg"  # noqa: E731
    places = list(COUNTRIES.values())
    out = {}
    clip = ClipReader("openai/clip-vit-large-patch14")
    cal_f = clip.image_features([img(c["id"]) for c in s["calibration"]])
    test_f = clip.image_features([img(t["id"]) for t in test])
    cal = Calibration.fit(clip.kind_scores([], features=cal_f))
    sims = clip.kind_scores([], features=test_f)
    out["kinds"] = [cal.pick(row, z=Z, top=TOP, kinds=KINDS) for row in sims]
    out["top1"] = [[KINDS[int(np.argmax(cal.z(row)))]] for row in sims]
    out["clip_rank"] = clip.rank_places([], places, features=test_f)
    del clip
    street = ClipReader("geolocal/StreetCLIP")
    out["streetclip_rank"] = street.rank_places([img(t["id"]) for t in test], places)
    json.dump(out, open(work / "read.json", "w"))
    print(f"read {len(test)} photos")
    return 0


def _run(masks, labels, grid_shape_cell, min_match=None):
    grid, cell = grid_shape_cell
    res = search(masks, labels, grid, min_match)
    return res.site_of(cell, grid) > 0, res.n_sites


def cmd_score(a) -> int:
    work = Path(a.work)
    s = json.load(open(work / "sample.json"))
    r = json.load(open(work / "read.json"))
    test = [t for t in s["test"] if t["kept"]]
    rng = np.random.default_rng(SEED + 1)
    rows = []
    for t, kinds, top1, crank, srank in zip(test, r["kinds"], r["top1"], r["clip_rank"], r["streetclip_rank"]):
        gi = t["group"]
        b = BBox(*s["boxes"][gi])
        frame = LocalFrame(*b.centre)
        grid = Grid.over(frame, b.west, b.south, b.east, b.north, CELL_M)
        masks = dict(np.load(work / f"masks_{gi}_{SEARCH_M:.0f}m.npz"))
        truth = COUNTRIES[t["country"]]
        row = {"group": gi, "country": t["country"], "n_kinds": len(kinds), "n_map_kinds": len(t["map_kinds"]),
               "kinds_right": sum(k in t["map_kinds"] for k in kinds),
               "clip_country_rank": crank.index(truth) + 1, "streetclip_country_rank": srank.index(truth) + 1}
        k = len(kinds)
        draws = {
            "photo": kinds,
            "top1": top1,
            "best_case": list(rng.choice(t["map_kinds"], min(k, len(t["map_kinds"])), replace=False)) if k and t["map_kinds"] else [],
            "chance": list(rng.choice(s["box_kinds"][gi], min(k, len(s["box_kinds"][gi])), replace=False)) if k and s["box_kinds"][gi] else [],
        }
        for mode, labels in draws.items():
            if not labels:
                continue
            found, sites = _run(masks, labels, (grid, t["cell"]))
            row[f"{mode}_found"], row[f"{mode}_sites"] = int(found), sites
            if len(labels) >= 2:
                found, sites = _run(masks, labels, (grid, t["cell"]), len(labels) - 1)
                row[f"{mode}_found_relaxed"], row[f"{mode}_sites_relaxed"] = int(found), sites
        row["kinds_said"] = " ".join(kinds)
        row["kinds_said_right"] = " ".join(k for k in kinds if k in t["map_kinds"])
        rows.append(row)

    summary = []
    n = len(rows)
    for mode in ("photo", "top1", "best_case", "chance"):
        for relaxed in ("", "_relaxed"):
            key = f"{mode}_found{relaxed}"
            have = [x for x in rows if key in x]
            if not have:
                continue
            found = [x for x in have if x[key]]
            sites = [x[f"{mode}_sites{relaxed}"] for x in found]
            summary.append({
                "clues": mode, "rule": "n-1 of n" if relaxed else "all", "photos": n, "with_clues": len(have),
                "share_with_clues": round(len(have) / n, 3), "found": len(found),
                "share_found": round(len(found) / len(have), 3),
                "median_sites_when_found": statistics.median(sites) if sites else "",
                "found_within_10_sites": sum(v <= 10 for v in sites),
                "share_of_all_photos_found_within_10": round(sum(v <= 10 for v in sites) / n, 3),
            })
    # Does the model beat guessing, kind by kind?
    base = {k: sum(k in t["map_kinds"] for t in test) / n for k in KINDS}
    per_kind = []
    for k in KINDS:
        said = [x for x in rows if k in x["kinds_said"].split()]
        if not said:
            continue
        right = sum(k in x["kinds_said_right"].split() for x in said)
        per_kind.append({"clues": f"kind:{k}", "rule": "said", "photos": len(said), "found": right,
                         "share_found": round(right / len(said), 3),
                         "base_rate_all_photos": round(base[k], 3)})
    for model in ("clip", "streetclip"):
        ranks = [x[f"{model}_country_rank"] for x in rows]
        summary.append({"clues": f"country:{model}", "rule": "top1", "photos": n, "found": sum(v == 1 for v in ranks),
                        "share_found": round(sum(v == 1 for v in ranks) / n, 3)})
        summary.append({"clues": f"country:{model}", "rule": "top3", "photos": n, "found": sum(v <= 3 for v in ranks),
                        "share_found": round(sum(v <= 3 for v in ranks) / n, 3)})
    summary += per_kind

    out = Path(a.out)
    for name, data in (("photo_clues.csv", rows), ("photo_summary.csv", summary)):
        keys = list(dict.fromkeys(k for x in data for k in x))
        with open(out / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            w.writerows(data)
    (out / "PHOTO_RUN.md").write_text(
        f"OpenStreetView-5M test split; seed {SEED}; {n} photos in {len(s['boxes'])} boxes of "
        f"{2 * HALF_BOX_M / 1000:.0f} km ({s['dropped']} photos outside their box dropped); "
        f"calibration {len(s['calibration'])} photos; Overture release {RELEASE}; cell {CELL_M} m; near {NEAR_M} m; search {SEARCH_M:.0f} m; "
        f"kinds with z >= {Z}, at most {TOP}; models openai/clip-vit-large-patch14 and geolocal/StreetCLIP.\n"
        f"Groups per country: {json.dumps(s['per_country'], sort_keys=True)}\n"
    )
    print(f"scored {n} photos")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("sample")
    p.add_argument("--osv-csv", required=True, type=Path)
    p.add_argument("--zips", required=True, type=Path)
    p.add_argument("--work", required=True, type=Path)
    p.add_argument("--cache", default=Path(".cache/overture"), type=Path)
    p = sub.add_parser("read")
    p.add_argument("--work", required=True, type=Path)
    p = sub.add_parser("score")
    p.add_argument("--work", required=True, type=Path)
    p.add_argument("--out", default=Path(__file__).resolve().parents[1] / "results", type=Path)
    a = ap.parse_args()
    return {"sample": cmd_sample, "read": cmd_read, "score": cmd_score}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
