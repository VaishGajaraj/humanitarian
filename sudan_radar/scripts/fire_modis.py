"""Did MODIS, the older fire sensor, flag the same confirmed burned villages? (exploratory)

Companion to fire_check.py, which tested NOAA's VIIRS product under a pre-registered plan.
This run was not pre-registered: it reuses the same sites, windows, shifted discs and
year-later weeks, and reads NASA's MODIS daily fire mask (MOD14A1 from Terra, MYD14A1 from
Aqua, collection 6.1, 1 km sinusoidal grid) from Microsoft's Planetary Computer.

Why it matters: MODIS is the record that goes back to 2000, so it is the only fire
archive for older atrocities (Darfur 2003-04 included). If it misses far more of the
2024 burnings than VIIRS, studies that lean on it alone undercount.

  fire_modis.py scan      read the fire mask at each disc, day by day, and write per-disc,
                          per-day class counts to local/fire_modis/ (git-ignored)
  fire_modis.py summary   print aggregate rates only

A "look" here is one satellite-day: the daily product already merges that satellite's
day and night passes. Pixels count when their centre is within --radius-km of the site's
centre (default 1 km, as for VIIRS; at 1 km pixels that is 3 to 5 pixels).
Footprints are read only through load_local_aois. Nothing positional is printed.
"""

from __future__ import annotations

import json
import math
import statistics
import sys
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fire_check as fc  # noqa: E402

ROOT = fc.ROOT
LOCAL = ROOT / "local" / "fire_modis"
STAC = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
TOKEN = "https://planetarycomputer.microsoft.com/api/sas/v1/token/modiseuwest/modis-061-cogs"
COLLECTION = "modis-14A1-061"
R_SIN = 6371007.181  # sphere radius of the MODIS sinusoidal grid (m)
TILE_M = 1111950.5197665233
PIX_M = TILE_M / 1200
X0, Y0 = -20015109.355798, 10007554.677899
RADIUS_KM = 1.0


def sinusoidal(lon: float, lat: float) -> tuple[float, float]:
    """Longitude and latitude (degrees) to MODIS sinusoidal metres."""
    lam, phi = math.radians(lon), math.radians(lat)
    return R_SIN * lam * math.cos(phi), R_SIN * phi


def tile_pixels(lon: float, lat: float, radius_km: float) -> dict[tuple[int, int], list[tuple[int, int]]]:
    """Grid cells whose centres lie within radius_km of (lon, lat), grouped by tile (h, v).

    Distances are measured on the sinusoidal grid, which is close to true near the
    centre meridian and at the latitudes of Sudan (shear at 24 E, 14 N is under 2%)."""
    x, y = sinusoidal(lon, lat)
    col, row = (x - X0) / PIX_M, (Y0 - y) / PIX_M
    reach = int(math.ceil(radius_km * 1000 / PIX_M)) + 1
    out: dict[tuple[int, int], list[tuple[int, int]]] = defaultdict(list)
    for r in range(int(row) - reach, int(row) + reach + 1):
        for c in range(int(col) - reach, int(col) + reach + 1):
            cx, cy = X0 + (c + 0.5) * PIX_M, Y0 - (r + 0.5) * PIX_M
            if math.hypot(cx - x, cy - y) <= radius_km * 1000:
                out[(c // 1200, r // 1200)].append((r % 1200, c % 1200))
    return dict(out)


def counts_from_mask(mask: np.ndarray) -> list[int]:
    """Class counts 0..9 of the MODIS fire mask (same layout as the VIIRS classes used in
    fire_check.look: 4 cloud, 5 non-fire land, 7-9 fire low, nominal, high)."""
    return np.bincount(mask.ravel().astype(np.int64), minlength=10)[:10].tolist()


def search_items(h: int, v: int, start: date, end: date) -> list[dict]:
    """8-day fire-mask items for one tile whose span touches [start, end], both satellites."""
    lon, lat = tile_centre(h, v)
    # A small box at the tile's centre (not at any site) picks the tile's items.
    q = {"collections": [COLLECTION], "bbox": [lon - 0.01, lat - 0.01, lon + 0.01, lat + 0.01],
         "datetime": f"{start - timedelta(days=8)}/{end + timedelta(days=1)}", "limit": 200}
    feats, body, url = [], q, STAC
    while url:  # follow the "next" links: one page is not the whole answer
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        page = json.load(urllib.request.urlopen(req, timeout=120))
        feats += page["features"]
        nxt = [l for l in page.get("links", []) if l.get("rel") == "next"]
        url, body = (nxt[0]["href"], nxt[0].get("body", body)) if nxt else (None, None)
    tag = f"h{h:02d}v{v:02d}"
    return [f for f in feats if tag in f["id"]]


def tile_centre(h: int, v: int) -> tuple[float, float]:
    x, y = X0 + (h + 0.5) * TILE_M, Y0 - (v + 0.5) * TILE_M
    lat = y / R_SIN
    return math.degrees(x / (R_SIN * math.cos(lat))), math.degrees(lat)


_token: dict = {}


def signed(href: str) -> str:
    if "t" not in _token:
        _token["t"] = json.load(urllib.request.urlopen(TOKEN, timeout=60))["token"]
    return href + "?" + _token["t"]


def read_item(item: dict) -> tuple[list[date], np.ndarray]:
    """All 8 daily bands of one item's FireMask, and their dates."""
    import rasterio
    with rasterio.open(signed(item["assets"]["FireMask"]["href"])) as src:
        days = [date.fromisoformat(d) for d in src.tags()["Dates"].split()]
        return days, src.read()


def scan(event_files=None, aois_path=None, radius_km: float = RADIUS_KM, threads: int = 8):
    LOCAL.mkdir(parents=True, exist_ok=True)
    ds = fc.discs(fc.load_sites(event_files, aois_path), fc.SHIFT_KM)
    # (tile, satellite-day) -> list of (disc, rows, cols), so each item is read once.
    need: dict[tuple[int, int], list[tuple[dict, list]]] = defaultdict(list)
    for d in ds:
        for tile, pix in tile_pixels(d["lon"], d["lat"], radius_km).items():
            need[tile].append((d, pix))
    items = {}
    for tile, entries in need.items():
        lo = min(d["start"] for d, _ in entries)
        hi = max(d["end"] for d, _ in entries)
        for it in search_items(*tile, lo, hi):
            items[it["id"]] = (tile, it)
    print(f"discs {len(ds)}, tiles {len(need)}, items {len(items)}", flush=True)

    def one(entry):
        tile, it = entry
        try:
            days, arr = read_item(it)
        except Exception as e:  # noqa: BLE001 - logged and counted in the summary
            return it["id"], None, repr(e)
        sat = "terra" if it["id"].startswith("MOD") else "aqua"
        recs = []
        for d, pix in need[tile]:
            rows, cols = zip(*pix)
            for i, day in enumerate(days):
                if d["start"] <= day <= d["end"]:
                    recs.append({"disc": d["n"], "sat": sat, "day": day.isoformat(),
                                 "counts": counts_from_mask(arr[i][list(rows), list(cols)])})
        return it["id"], recs, None

    failed, n = [], 0
    with open(LOCAL / "records.jsonl", "w") as out, ThreadPoolExecutor(threads) as pool:
        for iid, recs, err in pool.map(one, items.values()):
            if err:
                failed.append(f"{iid}\t{err}")
                continue
            for r in recs:
                out.write(json.dumps(r) + "\n")
            n += 1
    (LOCAL / "items_failed.txt").write_text("".join(f + "\n" for f in failed))
    print(f"items read {n}, failed {len(failed)}", flush=True)


def flagged_by_disc(recs: list[dict], min_class: int = 7) -> dict[str, bool]:
    out: dict[str, bool] = {}
    for r in recs:
        out[r["disc"]] = out.get(r["disc"], False) or sum(r["counts"][min_class:10]) > 0
    return out


def summary(event_files=None, aois_path=None, source_thermal=None, viirs_records=None):
    ds = fc.discs(fc.load_sites(event_files, aois_path), fc.SHIFT_KM)
    recs = fc.keyed([json.loads(l) for l in open(LOCAL / "records.jsonl")], ds)
    failed = [l for l in (LOCAL / "items_failed.txt").read_text().splitlines() if l]
    print(f"items that failed: {len(failed)}")
    by = defaultdict(list)
    for r in recs:
        by[r["disc"]].append(r)
    out = {}
    for group in dict.fromkeys(d["group"] for d in ds):
        for kind in ["site", "shift", "placebo"]:
            sel = [d for d in ds if d["group"] == group and d["kind"].startswith(kind)]
            seen = [d for d in sel if by[d["n"]]]
            prim = [d for d in seen if any(fc.look(r["counts"]) == "fire" for r in by[d["n"]])]
            sec = [d for d in seen if any(sum(r["counts"][8:10]) for r in by[d["n"]])]
            clear = sorted(sum(1 for r in by[d["n"]] if fc.look(r["counts"]) in ("fire", "clear")) for d in seen)
            out[(group, kind)] = (len(seen), len(prim))
            if len(seen) < 5:
                print(f"{group} {kind}: fewer than 5 discs seen, withheld")
                continue
            med = f"{statistics.median(clear):g}"
            print(f"{group} {kind}: discs {len(sel)}, seen {len(seen)}; with a MODIS flag (7-9) {len(prim)} "
                  f"({len(prim) / len(seen):.0%}), nominal or high (8-9) {len(sec)} ({len(sec) / len(seen):.0%}); "
                  f"clear satellite-days median {med} (range {clear[0]} to {clear[-1]})")
        (n1, f1), (n2, f2) = out[(group, "site")], out[(group, "shift")]
        if n1 >= 5 and n2 >= 5:
            print(f"{group} burned vs shifted, one-sided Fisher exact: p = {fc.fisher_one_sided(f1, n1 - f1, f2, n2 - f2):.3f}")
    sites = {d["n"]: d["site"] for d in ds if d["kind"] == "site"}
    modis = {sites[n]: v for n, v in flagged_by_disc(recs).items() if n in sites}
    if viirs_records:
        vrec = fc.keyed([json.loads(l) for l in open(viirs_records)], ds)
        vflag: dict[str, bool] = {}
        for r in vrec:
            if r["disc"] in sites:
                vflag[sites[r["disc"]]] = vflag.get(sites[r["disc"]], False) or fc.look(r["counts"]) == "fire"
        cells = fc.cross_with_source(modis, vflag)
        print(f"MODIS against NOAA VIIRS (fire_check run), pooled over {sum(cells.values())} burned sites:")
        for (v, m), k in cells.items():
            print(f"  VIIRS {'flagged' if v else 'no flag'}, MODIS {'flagged' if m else 'no flag'}: {fmt(k)}")
    if source_thermal:
        src = fc.read_source_thermal(source_thermal)
        cells = fc.cross_with_source(modis, src)
        print(f"MODIS against the source's own thermal check, pooled over {sum(cells.values())} burned sites:")
        for (s, m), k in cells.items():
            print(f"  source {'found a detection' if s else 'found none'}, MODIS {'flagged' if m else 'no flag'}: {fmt(k)}")


def fmt(k: int) -> str:
    return str(k) if k == 0 or k >= 5 else "fewer than 5, withheld"


def main(argv=None):
    import argparse
    global LOCAL
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["scan", "summary"])
    ap.add_argument("--events", nargs="+")
    ap.add_argument("--aois")
    ap.add_argument("--out", help="output folder under a local/ folder (default: local/fire_modis)")
    ap.add_argument("--radius-km", type=float, default=RADIUS_KM)
    ap.add_argument("--source-thermal", help="CSV (event_id, thermal) under a local/ folder")
    ap.add_argument("--viirs-records", help="records.jsonl from a fire_check.py scan, under a local/ folder")
    a = ap.parse_args(argv)
    if a.out:
        out = Path(a.out)
        if "local" not in out.resolve().parts:
            raise SystemExit("--out must be under a local/ folder, which git ignores")
        LOCAL = out
    if a.step == "scan":
        scan(a.events, a.aois, a.radius_km)
    else:
        summary(a.events, a.aois, a.source_thermal, a.viirs_records)


if __name__ == "__main__":
    main()
