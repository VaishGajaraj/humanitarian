"""Fourth test: look up names read off signs in the third test's photos.

Plan: results/README.md, section 6 (written and committed before the first run).
Runs on the third test's work folder, so the photos, boxes and map are the same:

    python scripts/sign_eval.py read  --work WORK   # needs common[vision]
    python scripts/sign_eval.py score --work WORK --cache CACHE --out results

`read` keeps the text it reads in WORK/signs.json (git-ignored, never committed).
`score` writes sign_clues.csv, sign_summary.csv and SIGN_RUN.md: group numbers and
counts only, no text, photo ids or coordinates.
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from math import comb
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import photo_eval as pe  # noqa: E402

from geolocate.features import LocalFrame  # noqa: E402
from geolocate.overture import RELEASE, BBox, fetch_area  # noqa: E402
from geolocate.search import Grid, search  # noqa: E402
from geolocate.signs import sign_search  # noqa: E402

MODEL = "florence-community/Florence-2-base"
WITHIN = 10


def _kept(work: Path) -> tuple[dict, list[dict]]:
    s = json.load(open(work / "sample.json"))
    return s, [t for t in s["test"] if t["kept"]]


def cmd_read(a) -> int:
    from hcommon.imagetext import TextReader

    work = Path(a.work)
    _, test = _kept(work)
    reader = TextReader(MODEL)
    lines = [reader.read(work / "img" / f"{t['id']}.jpg") for t in test]
    json.dump({"model": MODEL, "lines": lines}, open(work / "signs.json", "w"), ensure_ascii=False)
    print(f"read {len(test)} photos; {sum(bool(x) for x in lines)} with any text")
    return 0


def derangement(test: list[dict], seed: int) -> list[int]:
    """For each photo, another photo whose box its text is searched in (a permutation).

    Within each country the photos are shuffled and rotated by the smallest shift that
    sends no photo to its own group. Photos of a country with one group go into a shared
    pool, rotated the same way.
    """
    rng = np.random.default_rng(seed)
    target = [-1] * len(test)

    def rotate(idx: list[int]) -> list[int] | None:
        for shift in range(1, len(idx)):
            if all(test[idx[i]]["group"] != test[idx[(i + shift) % len(idx)]]["group"] for i in range(len(idx))):
                return [idx[(i + shift) % len(idx)] for i in range(len(idx))]
        return None

    pool = []
    for c in sorted({t["country"] for t in test}):
        idx = [i for i, t in enumerate(test) if t["country"] == c]
        idx = [idx[j] for j in rng.permutation(len(idx))]
        r = rotate(idx)
        if r is None:
            pool += idx
            continue
        for i, j in zip(idx, r):
            target[i] = j
    if pool:
        pool = [pool[j] for j in rng.permutation(len(pool))]
        r = rotate(pool)
        if r is None:
            raise SystemExit("no derangement for the pooled photos")
        for i, j in zip(pool, r):
            target[i] = j
    return target


def sign_test_p(wins: int, losses: int) -> float:
    """One-sided exact sign test: P(at least `wins` of wins+losses) at one half."""
    n = wins + losses
    return sum(comb(n, k) for k in range(wins, n + 1)) / 2**n if n else 1.0


def cmd_score(a) -> int:
    work = Path(a.work)
    s, test = _kept(work)
    read = json.load(open(work / "signs.json"))
    lines = read["lines"]
    kinds = json.load(open(work / "read.json"))["kinds"]
    other = derangement(test, pe.SEED)

    boxes = [BBox(*b) for b in s["boxes"]]
    cache = {}

    def area(gi):
        if gi not in cache:
            b = boxes[gi]
            frame = LocalFrame(*b.centre)
            cache[gi] = (fetch_area(b, Path(a.cache)), frame, Grid.over(frame, b.west, b.south, b.east, b.north, pe.CELL_M))
        return cache[gi]

    rows = []
    for i, t in enumerate(test):
        gi = t["group"]
        tables, frame, grid = area(gi)
        own = sign_search(tables, frame, grid, lines[i], pe.SEARCH_M)
        site = own.result.site_of(t["cell"], grid)
        row = {"group": gi, "country": t["country"], "lines_read": len(lines[i]), "lines_kept": own.lines_kept,
               "lines_matched": own.lines_matched, "top_score": own.top_score,
               "sign_found": int(site > 0), "sign_sites": own.result.n_sites}
        # Chance: this photo's text searched in another photo's box.
        j = other[i]
        tj = test[j]
        tables_j, frame_j, grid_j = area(tj["group"])
        ch = sign_search(tables_j, frame_j, grid_j, lines[i], pe.SEARCH_M)
        row["chance_found"] = int(ch.result.site_of(tj["cell"], grid_j) > 0)
        row["chance_sites"] = ch.result.n_sites
        # Combined: sign sites that also have the photo's clue kinds (third test) nearby.
        if own.result.n_sites and kinds[i]:
            masks = dict(np.load(work / f"masks_{gi}_{pe.SEARCH_M:.0f}m.npz"))
            kind_cells = search(masks, kinds[i], grid).labels.ravel() > 0
            sign_cells = own.result.labels.ravel() > 0
            from scipy import ndimage

            both = (sign_cells & kind_cells).reshape(grid.ny, grid.nx)
            lab, n = ndimage.label(both, structure=np.ones((3, 3), dtype=int))
            row["combined_found"] = int(lab.ravel()[t["cell"]] > 0) if t["cell"] is not None else 0
            row["combined_sites"] = int(n)
        rows.append(row)

    n = len(rows)
    within = lambda x, m: bool(x[f"{m}_found"]) and 0 < x[f"{m}_sites"] <= WITHIN  # noqa: E731
    summary = [
        {"measure": "photos", "count": n, "share": 1.0},
        {"measure": "any text read", "count": sum(x["lines_read"] > 0 for x in rows)},
        {"measure": "any line kept", "count": sum(x["lines_kept"] > 0 for x in rows)},
        {"measure": "any line matched in own box", "count": sum(x["lines_matched"] > 0 for x in rows)},
        {"measure": "sign: found", "count": sum(x["sign_found"] for x in rows)},
        {"measure": f"sign: found within {WITHIN} sites", "count": sum(within(x, "sign") for x in rows)},
        {"measure": "chance: any line matched in other box", "count": sum(x["chance_sites"] > 0 for x in rows)},
        {"measure": "chance: found", "count": sum(x["chance_found"] for x in rows)},
        {"measure": f"chance: found within {WITHIN} sites", "count": sum(within(x, "chance") for x in rows)},
    ]
    have_comb = [x for x in rows if "combined_found" in x]
    summary += [
        {"measure": "combined: photos with sign sites and clue kinds", "count": len(have_comb)},
        {"measure": f"combined: found within {WITHIN} sites", "count": sum(within(x, "combined") for x in have_comb)},
    ]
    for r in summary:
        r.setdefault("share", round(r["count"] / n, 3))
    sites = [x["sign_sites"] for x in rows if x["sign_found"]]
    wins = sum(within(x, "sign") and not within(x, "chance") for x in rows)
    losses = sum(within(x, "chance") and not within(x, "sign") for x in rows)
    verdict = "too small to judge" if wins + losses < 5 else ("supported" if sign_test_p(wins, losses) < 0.05 else "not supported")
    summary.append({"measure": "sign: median sites when found", "count": statistics.median(sites) if sites else ""})
    summary.append({"measure": "H1 photos where sign beats chance / chance beats sign", "count": f"{wins}/{losses}",
                    "share": round(sign_test_p(wins, losses), 4)})
    summary.append({"measure": "H1 verdict", "count": verdict})

    out = Path(a.out)
    for name, data in (("sign_clues.csv", rows), ("sign_summary.csv", summary)):
        keys = list(dict.fromkeys(k for x in data for k in x))
        with open(out / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=keys)
            w.writeheader()
            w.writerows(data)
    (out / "SIGN_RUN.md").write_text(
        f"Fourth test (signs). Same {n} photos and {len(boxes)} boxes as the third test (seed {pe.SEED}); "
        f"Overture release {RELEASE}; cell {pe.CELL_M} m; near {pe.NEAR_M} m; reader {read['model']} "
        f"task <OCR_WITH_REGION>, greedy. Chance: each photo's text searched in another photo's box "
        f"(derangement, seed {pe.SEED}, same country where possible). H1 sign test p = {sign_test_p(wins, losses):.4f} "
        f"on {wins + losses} differing photos: {verdict}.\n"
    )
    print(f"scored {n} photos: {verdict}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read")
    r.add_argument("--work", required=True)
    r.set_defaults(fn=cmd_read)
    sc = sub.add_parser("score")
    sc.add_argument("--work", required=True)
    sc.add_argument("--cache", required=True)
    sc.add_argument("--out", required=True)
    sc.set_defaults(fn=cmd_score)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
