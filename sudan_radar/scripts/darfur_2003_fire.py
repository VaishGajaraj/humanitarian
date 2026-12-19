"""Amendment 8: does the MODIS fire record see the 2003-04 Darfur burnings?

Test set: the US State Department's "Darfur Damaged and Destroyed Villages" list (December
2010, Humanitarian Data Exchange, CC0), read from a copy under local/. Fire record: NASA's
MODIS daily fire mask (MOD14A1 Terra, MYD14A1 Aqua, collection 6.1) from Microsoft's
Planetary Computer, read through the helpers in fire_modis.py.

  darfur_2003_fire.py prepare --csv sudan_radar/local/darfur2003/villages_2010.csv
        pick the burned, damaged and comparison sets as amendment 8 fixes them, and write
        them to local/darfur2003/sets.json
  darfur_2003_fire.py scan
        read the fire mask around every village, 2000 to 2004, and write per-village flags
        to local/darfur2003/flags.json
  darfur_2003_fire.py summary
        print rates, differences and intervals for the whole list only

Nothing positional or named is printed or written outside local/.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fire_modis as fm  # noqa: E402

LOCAL = Path(__file__).resolve().parents[1] / "local" / "darfur2003"
WAR = (date(2003, 1, 1), date(2004, 12, 31))
PREWAR = (date(2000, 3, 1), date(2002, 2, 28))
CELL_DEG = 0.5
RADIUS_KM = 1.0
SEED, RESAMPLES = 7, 2000


def cell(lon: float, lat: float) -> str:
    return f"{math.floor(lon / CELL_DEG)}:{math.floor(lat / CELL_DEG)}"


def in_range(row: dict) -> bool:
    years = {row.get("YR_RANGE1", "").strip(), row.get("YR_RANGE2", "").strip()}
    return bool(years) and years <= {"2003", "2004"}


def pick_sets(rows: list[dict]) -> tuple[list[dict], dict]:
    """Sets exactly as amendment 8 defines them. Returns villages and drop counts."""
    out, dropped = [], defaultdict(int)
    for i, row in enumerate(rows):
        status = row["STATUS"].strip().upper()
        try:
            lat, lon = float(row["LAT_DD"]), float(row["LONG_DD"])
        except (TypeError, ValueError):
            dropped["no position"] += 1
            continue
        size = row.get("APROX_STR2", "").strip()
        base = {"i": i, "lon": lon, "lat": lat, "cell": cell(lon, lat),
                "year": row.get("YR_CONFIRM", "").strip(), "size": float(size) if size else None}
        if status == "DESTROYED" and in_range(row):
            out.append({**base, "set": "burned"})
        elif status == "DAMAGED" and in_range(row):
            out.append({**base, "set": "damaged"})
        elif status == "NO DAMAGE":
            out.append({**base, "set": "nodamage"})
    burned_cells = {v["cell"] for v in out if v["set"] == "burned"}
    kept = []
    for v in out:
        if v["set"] == "nodamage":
            if v["cell"] in burned_cells:
                kept.append({**v, "set": "comparison"})
            else:
                dropped["no damage outside burned cells"] += 1
        else:
            kept.append(v)
    return kept, dict(dropped)


def prepare(csv_path: Path) -> None:
    if "local" not in csv_path.resolve().parts:
        raise SystemExit("the village list must be read from a local/ folder")
    rows = list(csv.DictReader(csv_path.open(encoding="latin-1")))
    villages, dropped = pick_sets(rows)
    LOCAL.mkdir(parents=True, exist_ok=True)
    (LOCAL / "sets.json").write_text(json.dumps(villages))
    counts = defaultdict(int)
    for v in villages:
        counts[v["set"]] += 1
    print(json.dumps({"rows": len(rows), "sets": dict(counts), "dropped": dropped,
                      "cells_with_burned": len({v['cell'] for v in villages if v['set'] == 'burned'})}))


def flags_path(radius_km: float) -> Path:
    """flags.json for the pre-registered 1 km; flags_<r>km.json for exploratory radii."""
    return LOCAL / ("flags.json" if radius_km == RADIUS_KM else f"flags_{radius_km:g}km.json")


def scan(threads: int = 8, radius_km: float = RADIUS_KM) -> None:
    villages = json.loads((LOCAL / "sets.json").read_text())
    need: dict[tuple[int, int], list[tuple[int, list]]] = defaultdict(list)
    for k, v in enumerate(villages):
        for tile, pix in fm.tile_pixels(v["lon"], v["lat"], radius_km).items():
            need[tile].append((k, pix))
    items = {}
    for tile in need:
        for it in fm.search_items(*tile, PREWAR[0], WAR[1]):
            items[it["id"]] = (tile, it)
    print(f"villages {len(villages)}, tiles {len(need)}, items {len(items)}", flush=True)

    def one(entry):
        tile, it = entry
        sat = "terra" if it["id"].startswith("MOD") else "aqua"
        for attempt in range(3):
            try:
                days, arr = fm.read_item(it)
                break
            except Exception as err:  # noqa: BLE001 - retried, then counted
                last = repr(err)
        else:
            return it["id"], None, last[:200]
        hits = []
        fire = arr >= 7
        for k, pix in need[tile]:
            rows, cols = zip(*pix)
            sub = fire[:, list(rows), list(cols)].any(axis=1)
            for i, day in enumerate(days):
                if sub[i]:
                    hits.append((k, sat, day.isoformat()))
        return it["id"], (sat, [d.isoformat() for d in days], hits), None

    fire_days: dict[int, list] = defaultdict(list)
    looks = defaultdict(int)
    failed = []
    with ThreadPoolExecutor(threads) as pool:
        for n, (iid, res, err) in enumerate(pool.map(one, items.values()), 1):
            if err:
                failed.append(iid)
                continue
            sat, days, hits = res
            looks[sat] += len(days)
            for k, s, d in hits:
                fire_days[k].append([s, d])
            if n % 100 == 0:
                print(f"{n} of {len(items)} items read", flush=True)
    flags_path(radius_km).write_text(json.dumps({"fire_days": fire_days, "failed": failed,
                                                  "satellite_days": looks}))
    print(json.dumps({"items_failed": len(failed), "satellite_days": looks}))


def flags(villages: list[dict], fire_days: dict) -> list[dict]:
    """Per village: flagged in the war years (any satellite), war years Terra, pre-war Terra."""
    out = []
    for k, v in enumerate(villages):
        days = [(s, date.fromisoformat(d)) for s, d in fire_days.get(str(k), [])]
        war = [s for s, d in days if WAR[0] <= d <= WAR[1]]
        pre = [s for s, d in days if PREWAR[0] <= d <= PREWAR[1] and s == "terra"]
        out.append({**v, "war_any": bool(war), "war_terra": "terra" in war, "prewar_terra": bool(pre)})
    return out


def block_bootstrap(groups: dict[str, list], stat, resamples: int = RESAMPLES, seed: int = SEED):
    """95% interval of stat(list of villages) resampling whole cells with replacement."""
    rng = random.Random(seed)
    keys = sorted(groups)
    vals = []
    for _ in range(resamples):
        pick = [v for key in (rng.choice(keys) for _ in keys) for v in groups[key]]
        s = stat(pick)
        if s is not None and not math.isnan(s):
            vals.append(s)
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def rate(vs: list[dict], key: str, kind: str):
    sel = [v[key] for v in vs if v["set"] == kind]
    return sum(sel) / len(sel) if sel else math.nan


def summary(radius_km: float = RADIUS_KM) -> dict:
    villages = json.loads((LOCAL / "sets.json").read_text())
    data = json.loads(flags_path(radius_km).read_text())
    vs = flags(villages, data["fire_days"])
    by_cell = defaultdict(list)
    for v in vs:
        by_cell[v["cell"]].append(v)

    def diff_a(pick):
        return rate(pick, "war_any", "burned") - rate(pick, "war_any", "comparison")

    def diff_b(pick):
        return rate(pick, "war_terra", "burned") - rate(pick, "prewar_terra", "burned")

    def burned_rate(pick):
        return rate(pick, "war_any", "burned")

    a, b = diff_a(vs), diff_b(vs)
    a_ci, b_ci, r_ci = block_bootstrap(by_cell, diff_a), block_bootstrap(by_cell, diff_b), block_bootstrap(by_cell, burned_rate)
    burned = [v for v in vs if v["set"] == "burned"]
    sizes = sorted(v["size"] for v in burned if v["size"] is not None)
    cuts = [sizes[len(sizes) // 3], sizes[2 * len(sizes) // 3]] if sizes else []

    def tercile(v):
        if v["size"] is None:
            return "size not given"
        return "small" if v["size"] < cuts[0] else ("large" if v["size"] >= cuts[1] else "middle")

    out = {
        "counts": {k: sum(1 for v in vs if v["set"] == k) for k in ("burned", "damaged", "comparison")},
        "cells": len(by_cell),
        "items_failed": len(data["failed"]),
        "burned_flag_rate_2003_04": [round(rate(vs, "war_any", "burned"), 3), [round(x, 3) for x in r_ci]],
        "comparison_flag_rate_2003_04": round(rate(vs, "war_any", "comparison"), 3),
        "damaged_flag_rate_2003_04": round(rate(vs, "war_any", "damaged"), 3),
        "H8a_burned_minus_comparison": [round(a, 3), [round(x, 3) for x in a_ci],
                                        "pass" if a >= 0.15 and a_ci[0] > 0 else "fail"],
        "terra_burned_2003_04": round(rate(vs, "war_terra", "burned"), 3),
        "terra_burned_prewar_2000_02": round(rate(vs, "prewar_terra", "burned"), 3),
        "terra_comparison_2003_04": round(rate(vs, "war_terra", "comparison"), 3),
        "terra_comparison_prewar_2000_02": round(rate(vs, "prewar_terra", "comparison"), 3),
        "H8b_war_minus_prewar_terra": [round(b, 3), [round(x, 3) for x in b_ci],
                                       "pass" if b >= 0.10 and b_ci[0] > 0 else "fail"],
        "by_year_confirmed": {},
        "by_size": {"cuts_structures": cuts},
    }
    for y in sorted({v["year"] for v in burned}):
        sel = [v for v in burned if v["year"] == y]
        out["by_year_confirmed"][y or "none"] = [len(sel), round(sum(v["war_any"] for v in sel) / len(sel), 3)]
    for t in ("small", "middle", "large", "size not given"):
        sel = [v for v in burned if tercile(v) == t]
        if sel:
            out["by_size"][t] = [len(sel), round(sum(v["war_any"] for v in sel) / len(sel), 3)]
    print(json.dumps(out, indent=1))
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    pp = sub.add_parser("prepare")
    pp.add_argument("--csv", type=Path, required=True)
    ps = sub.add_parser("scan")
    ps.add_argument("--threads", type=int, default=8)
    ps.add_argument("--radius-km", type=float, default=RADIUS_KM, help="1 km is pre-registered; others are exploratory")
    pm = sub.add_parser("summary")
    pm.add_argument("--radius-km", type=float, default=RADIUS_KM)
    a = p.parse_args(argv)
    if a.cmd == "prepare":
        prepare(a.csv)
    elif a.cmd == "scan":
        scan(a.threads, a.radius_km)
    else:
        summary(a.radius_km)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
