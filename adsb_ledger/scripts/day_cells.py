"""Count, per 1-degree square, what open flight tracking (adsb.lol) heard on one day.

    python day_cells.py YYYY.MM.DD OUT.csv

Streams that day's public archive (github.com/adsblol/globe_history_YYYY, ODbL) through
tar without saving it and reads every aircraft trace. "Heard" counts every position
that a ground receiver produced, whether heard directly (ADS-B), by multilateration or
relayed (TIS-B, ADS-R). Positions of type "adsc" (satellite-relayed ADS-C, if any) are
skipped, so that only ground reception counts. Every day's tally of position types is
written to the .json beside OUT, so the claim that the archive is ground-only can be
checked rather than assumed.

It also infers where aircraft flew without being heard. When an aircraft's trace has a
gap of more than 5 minutes and at most 4 hours, both ends are airborne at 10,000 ft or
higher, and the implied speed is 150 to 600 knots, the great-circle path across the gap
is walked every 20 km or less and each 15-minute slot along it is counted as flown but
unheard in the square it falls in, unless that aircraft was heard there in that slot.

Per square it writes counts only, never an aircraft id:
  heard     distinct (aircraft, 15-minute slot) pairs heard in the square
  unheard   distinct (aircraft, 15-minute slot) pairs inferred flown there but not heard
  aircraft  distinct aircraft heard in the square
  nic_n     airborne direct ADS-B positions (types starting "adsb_") that carried a NIC
            value (integrity of the GPS fix); ground positions are left out
  nic_low   of those, positions with NIC below 7 (the usual sign of GPS interference)

These thresholds were set before any sample day was counted (see ../README.md).

Which release is used (prod or staging, the larger) is written to a .json beside OUT.
"""
from __future__ import annotations

import gzip
import json
import math
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

SLOT = 900  # seconds
GAP_MIN, GAP_MAX = 300.0, 4 * 3600.0
ALT_MIN = 10_000
KT_MIN, KT_MAX = 150.0, 600.0
STEP_KM = 20.0


def _length(url: str, tries: int = 3) -> int | None:
    """Size of a file in the archive, or None if it is not there (404).

    Any other failure is tried again and then raised. Reading a time-out as "not there"
    would drop part of a split day, or pick the smaller copy of it, without a word."""
    req = urllib.request.Request(url, method="HEAD")
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310 (fixed https host)
                return int(r.headers.get("Content-Length", 0))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if attempt == tries - 1:
                raise
        except OSError:
            if attempt == tries - 1:
                raise
        time.sleep(2 * (attempt + 1))


def release_urls(day: str) -> tuple[str, list[str]]:
    year = day[:4]
    base = f"https://github.com/adsblol/globe_history_{year}/releases/download"
    best = None
    for kind in ("prod", "staging"):
        tag = f"v{day}-planes-readsb-{kind}-0"
        urls, size = [], 0
        # Older days are one .tar file; newer days are split into .tar.aa, .tar.ab, ...
        for suffix in ("tar", "tar.aa", "tar.ab", "tar.ac", "tar.ad"):
            if suffix == "tar.ab" and not urls:
                break
            url = f"{base}/{tag}/{tag}.{suffix}"
            length = _length(url)
            if length is None:
                if suffix == "tar":
                    continue
                break
            size += length
            urls.append(url)
            if suffix == "tar":
                break
        if urls and (best is None or size > best[2]):
            best = (tag, urls, size)
    if best is None:
        raise SystemExit(f"no release for {day}")
    return best[0], best[1]


def _xyz(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return (math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))


def _path(a, b, n):
    """n-1 interior points of the great circle from a to b, as fractions and lat/lon."""
    pa, pb = _xyz(*a), _xyz(*b)
    dot = max(-1.0, min(1.0, sum(x * y for x, y in zip(pa, pb))))
    om = math.acos(dot)
    for i in range(1, n):
        f = i / n
        if om < 1e-9:
            p = pa
        else:
            s1, s2 = math.sin((1 - f) * om) / math.sin(om), math.sin(f * om) / math.sin(om)
            p = tuple(s1 * x + s2 * y for x, y in zip(pa, pb))
        yield f, math.degrees(math.asin(max(-1.0, min(1.0, p[2])))), math.degrees(math.atan2(p[1], p[0]))


def _airborne(p):
    alt = p[3]
    return isinstance(alt, (int, float)) and alt >= ALT_MIN


def parse(blob: bytes):
    try:
        d = json.loads(gzip.decompress(blob))
    except OSError:
        d = json.loads(blob)
    t0 = float(d.get("timestamp", 0))
    heard, unheard, nic, types = {}, {}, {}, {}
    prev = None
    for p in d.get("trace", ()):
        lat, lon = p[1], p[2]
        if lat is None or lon is None:
            continue
        t = t0 + p[0]
        key = (int(lat // 1), int(lon // 1))
        kind = p[9] if len(p) > 9 else None
        types[kind] = types.get(kind, 0) + 1
        if kind == "adsc":
            continue
        heard.setdefault(key, set()).add(int(t // SLOT))
        det = p[8]
        if (kind and kind.startswith("adsb_") and isinstance(p[3], (int, float))
                and det and det.get("nic") is not None):
            c = nic.setdefault(key, [0, 0])
            c[0] += 1
            if det["nic"] < 7:
                c[1] += 1
        if prev is not None:
            dt = t - prev[0]
            if GAP_MIN < dt <= GAP_MAX and _airborne(prev[3]) and _airborne(p):
                a, b = (prev[1], prev[2]), (lat, lon)
                pa, pb = _xyz(*a), _xyz(*b)
                dot = max(-1.0, min(1.0, sum(x * y for x, y in zip(pa, pb))))
                km = 6371.0 * math.acos(dot)
                kt = km / 1.852 / (dt / 3600.0)
                if KT_MIN <= kt <= KT_MAX:
                    n = max(2, math.ceil(km / STEP_KM))
                    for f, la, lo in _path(a, b, n):
                        k2 = (int(la // 1), int(((lo + 180) % 360 - 180) // 1))
                        unheard.setdefault(k2, set()).add(int((prev[0] + f * dt) // SLOT))
        prev = (t, lat, lon, p)
    out = {}
    for k in set(heard) | set(unheard):
        h = heard.get(k, set())
        u = unheard.get(k, set()) - h
        c = nic.get(k, (0, 0))
        out[k] = (len(h), len(u), 1 if h else 0, c[0], c[1])
    return out, types


def blobs(stream):
    with tarfile.open(fileobj=stream, mode="r|") as tar:
        for m in tar:
            if m.isfile() and "/traces/" in m.name and "trace_full" in m.name:
                yield tar.extractfile(m).read()


def main(day: str, out: str) -> None:
    tag, urls = release_urls(day)
    curl = subprocess.Popen(["curl", "-sfL", "--retry", "5", *urls], stdout=subprocess.PIPE)
    tot = defaultdict(lambda: [0, 0, 0, 0, 0])
    files = 0
    type_counts: dict = defaultdict(int)
    with Pool(6) as pool:
        for cells, types in pool.imap_unordered(parse, blobs(curl.stdout), chunksize=64):
            files += 1
            for kind, n in types.items():
                type_counts[str(kind)] += n
            for k, vals in cells.items():
                acc = tot[k]
                for i, v in enumerate(vals):
                    acc[i] += v
    if curl.wait() != 0:
        raise SystemExit(f"download failed for {day}")
    with open(out, "w") as f:
        f.write("lat0,lon0,heard,unheard,aircraft,nic_n,nic_low\n")
        for k in sorted(tot):
            f.write(",".join(str(x) for x in (*k, *tot[k])) + "\n")
    Path(out).with_suffix(".json").write_text(
        json.dumps({"day": day, "release": tag, "files": urls, "trace_files": files,
                    "position_types": dict(sorted(type_counts.items()))}, indent=1)
    )


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
