"""Fetch GDELT 1.0 daily files for part 3 and keep only fighting rows in the study box.

Usage: python scripts/fetch_gdelt.py [--workers 4]
Writes local/gdelt/YYYY/YYYYMMDD.tsv (git-ignored) and local/gdelt/fetch_log.jsonl.
Pre-registered in PREREGISTRATION_gdelt.md: root codes 18, 19, 20; event dates
1 Nov 2013 to 31 Dec 2024, so files to 30 Jan 2025 (30-day lag rule).
"""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import date
from pathlib import Path

from hcommon import gdelt

from climex import rain

ROOTS = ("18", "19", "20")
FIRST, LAST_FILE = date(2013, 11, 1), date(2025, 1, 30)
LOCAL = Path(__file__).resolve().parents[1] / "local" / "gdelt"


def study_box() -> tuple[float, float, float, float]:
    b = rain.STUDY_BOX
    return (b.i0 * 0.25, b.j0 * 0.25, b.i1 * 0.25, b.j1 * 0.25)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    LOCAL.mkdir(parents=True, exist_ok=True)
    box = study_box()
    todo = list(gdelt.days(FIRST, LAST_FILE))
    with ProcessPoolExecutor(args.workers) as pool, (LOCAL / "fetch_log.jsonl").open("a") as log:
        jobs = {pool.submit(gdelt.fetch_day, d, LOCAL, roots=ROOTS, box=box): d for d in todo}
        for job in as_completed(jobs):
            try:
                record = job.result()
            except Exception as error:  # noqa: BLE001 (logged, rerun picks it up)
                record = {"day": jobs[job].isoformat(), "status": "error", "error": repr(error)[:200]}
            log.write(json.dumps(record) + "\n")
            log.flush()


if __name__ == "__main__":
    main()
