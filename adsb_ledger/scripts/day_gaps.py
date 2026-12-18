"""Count, per 1-degree square, cruise time and dropouts in open flight tracking on one day.

    python day_gaps.py YYYY.MM.DD OUT.csv

Streams the same public adsb.lol archive as day_cells.py (ODbL), without saving it. For
each pair of consecutive points of one aircraft, both at barometric altitude 25,000 ft or
higher, neither of type "adsc", at most 4 hours apart, the interval is credited to the
square of its great-circle midpoint:
  cruise_s  sum of all such intervals, in seconds
  gaps      intervals longer than 60 s whose implied speed is 150 to 600 knots
Counts only, never an aircraft id. Rules pre-registered in ../README.md (test H5).
"""
from __future__ import annotations

import gzip
import json
import math
import subprocess
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from day_cells import blobs, release_urls  # noqa: E402

CRUISE_FT = 25_000
GAP_S = 60.0
MAX_S = 4 * 3600.0
KT_MIN, KT_MAX = 150.0, 600.0


def _xyz(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return (math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))


def midpoint(a, b):
    pa, pb = _xyz(*a), _xyz(*b)
    m = [x + y for x, y in zip(pa, pb)]
    n = math.sqrt(sum(x * x for x in m))
    if n < 1e-12:
        return a
    m = [x / n for x in m]
    return math.degrees(math.asin(max(-1.0, min(1.0, m[2])))), math.degrees(math.atan2(m[1], m[0]))


def km_between(a, b):
    pa, pb = _xyz(*a), _xyz(*b)
    return 6371.0 * math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(pa, pb)))))


def cruising(p):
    alt = p[3]
    kind = p[9] if len(p) > 9 else None
    return (p[1] is not None and p[2] is not None and isinstance(alt, (int, float))
            and alt >= CRUISE_FT and kind != "adsc")


def parse_trace(d: dict) -> dict:
    out: dict = {}
    prev = None
    for p in d.get("trace", ()):
        if not cruising(p):
            prev = None
            continue
        if prev is not None:
            dt = p[0] - prev[0]
            if 0 < dt <= MAX_S:
                a, b = (prev[1], prev[2]), (p[1], p[2])
                la, lo = midpoint(a, b)
                key = (int(la // 1), int(((lo + 180) % 360 - 180) // 1))
                c = out.setdefault(key, [0.0, 0])
                c[0] += dt
                if dt > GAP_S:
                    kt = km_between(a, b) / 1.852 / (dt / 3600.0)
                    if KT_MIN <= kt <= KT_MAX:
                        c[1] += 1
        prev = p
    return out


def parse(blob: bytes) -> dict:
    try:
        d = json.loads(gzip.decompress(blob))
    except OSError:
        d = json.loads(blob)
    return parse_trace(d)


def main(day: str, out: str) -> None:
    tag, urls = release_urls(day)
    curl = subprocess.Popen(["curl", "-sfL", "--retry", "5", *urls], stdout=subprocess.PIPE)
    tot = defaultdict(lambda: [0.0, 0])
    files = 0
    with Pool(6) as pool:
        for cells in pool.imap_unordered(parse, blobs(curl.stdout), chunksize=64):
            files += 1
            for k, (s, g) in cells.items():
                tot[k][0] += s
                tot[k][1] += g
    if curl.wait() != 0:
        raise SystemExit(f"download failed for {day}")
    with open(out, "w") as f:
        f.write("lat0,lon0,cruise_s,gaps\n")
        for k in sorted(tot):
            f.write(f"{k[0]},{k[1]},{round(tot[k][0])},{tot[k][1]}\n")
    Path(out).with_suffix(".json").write_text(
        json.dumps({"day": day, "release": tag, "files": urls, "trace_files": files}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
