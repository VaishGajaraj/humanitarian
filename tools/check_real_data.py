"""Fail CI if made-up data could reach a result, a ledger or a post.

    python tools/check_real_data.py

Made-up data is allowed in one place only: `tests/fixtures/` folders, where it checks
that the code runs. This check fails when

- a tracked file in any `results/` or `ledger/` folder mentions a simulation or
  synthetic, fake or made-up data (the fixtures stamp their output "simulated");
- any code outside a `tests/` folder imports or runs a fixture;
- a fixture file is missing the header that says it is made-up data;
- the top-level README, EDITORIAL.md's post ideas or a draft post mentions a
  simulation or synthetic, fake or made-up data.

Run it from the repository root. Only files tracked by git are checked. The exit code
is the number of problems, capped at 100.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

# Also catches fake_villages, faked, "made up", fabricated, dummy and mock data.
MADE_UP = re.compile(r"(?<![a-z])(simulat\w*|synthetic\w*|made[- ]up|fake\w*|fabricat\w*|dummy|mock(?:ed|s|ing|_\w+)?)\b", re.I)
FIXTURE_USE = re.compile(r"\bfixtures\b|\bfake_(seasons|season_run|village_run|plumbing_check)\b")
HEADER = "MADE-UP DATA FOR TESTING THE CODE ONLY."
# Checks that name fixture paths in order to scan or skip them, never to run them.
SCANNERS = {Path("tools/check_real_data.py"), Path("sudan_radar/scripts/check_public_safe.py")}


def tracked() -> list[Path]:
    out = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout
    return [Path(line) for line in out.splitlines() if line]


def problems(files: list[Path]) -> list[str]:
    found: list[str] = []

    def scan(path: Path, text: str, start: int = 1) -> None:
        for number, row in enumerate(text.splitlines(), start):
            hit = MADE_UP.search(row)
            if hit:
                found.append(f"{path}:{number}: mentions {hit.group(0)!r}")

    for path in files:
        parts = path.parts
        if not path.is_file():
            continue
        if "results" in parts or "ledger" in parts:
            try:
                scan(path, path.read_text(encoding="utf-8"))
            except UnicodeDecodeError:
                pass
        if path.suffix == ".py" and "tests" not in parts and path not in SCANNERS:
            for number, row in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if FIXTURE_USE.search(row):
                    found.append(f"{path}:{number}: code outside tests uses a fixture")
        if path.suffix == ".py" and "fixtures" in parts and path.name != "__init__.py":
            if HEADER not in path.read_text(encoding="utf-8")[:300]:
                found.append(f"{path}: fixture lacks the made-up data header")
        if path == Path("README.md") or (path.parts[:2] == ("posts", "drafts") and path.suffix == ".md"):
            scan(path, path.read_text(encoding="utf-8"))
        if path == Path("EDITORIAL.md"):
            text = path.read_text(encoding="utf-8")
            marker = text.find("## Post ideas")
            if marker >= 0:
                scan(path, text[marker:], text[:marker].count("\n") + 1)
    return found


def main() -> int:
    found = problems(tracked())
    for line in found:
        print(line)
    print(f"{len(found)} problem(s)")
    return min(len(found), 100)


if __name__ == "__main__":
    sys.exit(main())
