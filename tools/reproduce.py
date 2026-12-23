"""Rerun committed headline tables from their live sources and say what moved.

    python tools/reproduce.py                       # every check in tools/reproduce.json
    python tools/reproduce.py --only crisis-sudan   # one check
    python tools/reproduce.py --list                # what is checked, and what is not and why

Each check in `tools/reproduce.json` names a command that rebuilds a table from the live
archive into a scratch folder, the committed table it should match, the columns that
identify a row, and the columns to compare with their tolerance. A tolerance is absolute
("abs") or relative ("rel"); archives add and drop a scene now and then, so pass counts are
compared loosely and dark shares tightly.

A row present on one side only is a difference too. Rows outside the check's years are
ignored. A check that compares nothing (no rows left, a column missing from a table, two rows
with the same key, or an id nobody wrote) fails rather than passes. The exit code is the number of checks that differ or could not run, so CI fails
when a committed headline no longer reproduces.

Checks that cannot run here (their inputs are kept out of the repository, or need a login)
are listed under "not_rerun" in the same file with the reason, so the gap is written down
rather than hidden. Works for any project whose output is a CSV: the tool knows nothing
about radar.
"""

from __future__ import annotations

import argparse
import csv
import json
import shlex
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@dataclass
class Difference:
    key: tuple
    column: str
    committed: str | None
    rerun: str | None

    def line(self) -> str:
        where = " ".join(self.key)
        if self.column == "(row)":
            side = "committed only" if self.rerun is None else "rerun only"
            return f"{where}: row in {side}"
        return f"{where} {self.column}: committed {self.committed}, rerun {self.rerun}"


def within(a: str, b: str, rule: dict) -> bool:
    """Whether two cells agree under a tolerance rule ({"abs": x} or {"rel": x}; none means exact)."""
    if a == b:
        return True
    try:
        x, y = float(a), float(b)
    except (TypeError, ValueError):
        return False
    if "abs" in rule:
        return abs(x - y) <= rule["abs"] + 1e-12
    if "rel" in rule:
        return abs(x - y) <= rule["rel"] * max(abs(x), abs(y)) + 1e-12
    return x == y


def keep(row: dict, where: dict) -> bool:
    for column, allowed in where.items():
        value = row.get(column, "")
        if isinstance(allowed, list):
            if value not in [str(v) for v in allowed]:
                return False
        elif isinstance(allowed, dict):
            number = float(value)
            if "gte" in allowed and number < allowed["gte"]:
                return False
            if "lte" in allowed and number > allowed["lte"]:
                return False
    return True


def compare(committed: list[dict], rerun: list[dict], keys: list[str], columns: dict, where: dict) -> list[Difference]:
    def index(rows):
        out = {}
        for row in rows:
            if keep(row, where):
                key = tuple(str(row[k]) for k in keys)
                if key in out:
                    raise ValueError(f"two rows for {' '.join(key)}")
                out[key] = row
        return out

    a, b = index(committed), index(rerun)
    if not a:
        raise ValueError("no committed row to compare")
    for side, rows in (("committed", a), ("rerun", b)):
        for column in columns:
            if any(row.get(column) is None for row in rows.values()):
                raise ValueError(f"no column {column} in the {side} table")
    diffs = []
    for key in sorted(set(a) | set(b)):
        if key not in b:
            diffs.append(Difference(key, "(row)", "present", None))
            continue
        if key not in a:
            diffs.append(Difference(key, "(row)", None, "present"))
            continue
        for column, rule in columns.items():
            if not within(a[key].get(column), b[key].get(column), rule):
                diffs.append(Difference(key, column, a[key].get(column), b[key].get(column)))
    return diffs


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(line for line in handle if not line.startswith("#")))


def run_check(check: dict, scratch: Path, runner=subprocess.run) -> tuple[str, list[Difference], str]:
    out = scratch / check["id"]
    out.mkdir(parents=True, exist_ok=True)
    command = [part.replace("{out}", str(out)).replace("{local}", str(scratch / "local"))
               for part in shlex.split(check["command"])]
    done = runner(command, cwd=ROOT, capture_output=True, text=True)
    if done.returncode != 0:
        return "failed", [], (done.stderr or "")[-2000:]
    produced = out / check["produces"]
    if not produced.exists():
        return "failed", [], f"{check['produces']} was not written"
    try:
        diffs = compare(read_csv(ROOT / check["committed"]), read_csv(produced), check["keys"], check["columns"],
                        check.get("where", {}))
    except (KeyError, ValueError) as error:
        return "failed", [], f"could not compare: {error}"
    return ("differs" if diffs else "matches"), diffs, ""


def main(argv=None, runner=subprocess.run) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", type=Path, default=ROOT / "tools" / "reproduce.json")
    parser.add_argument("--only", default="", help="comma-separated check ids")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--report", type=Path, help="also write the result as Markdown here")
    parser.add_argument("--scratch", type=Path, help="keep the rebuilt tables here (default: a temporary folder)")
    args = parser.parse_args(argv)

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    checks = manifest["checks"]
    if args.only:
        wanted = {c.strip() for c in args.only.split(",")}
        unknown = wanted - {c["id"] for c in checks}
        if unknown:
            parser.error(f"no check called {', '.join(sorted(unknown))}; see --list")
        checks = [c for c in checks if c["id"] in wanted]
    if args.list:
        for c in manifest["checks"]:
            print(f"rerun  {c['id']}: {c['what']}")
        for c in manifest.get("not_rerun", []):
            print(f"not    {c['id']}: {c['why']}")
        return 0

    lines, problems = ["# Reproduce: committed headline tables rerun from live sources", ""], 0
    with tempfile.TemporaryDirectory() as tmp:
        scratch = args.scratch or Path(tmp)
        for check in checks:
            status, diffs, error = run_check(check, scratch, runner)
            problems += status != "matches"
            print(f"{check['id']}: {status}" + (f" ({len(diffs)} differences)" if diffs else ""))
            lines.append(f"## {check['id']}: {status}")
            lines.append("")
            lines.append(check["what"])
            lines.append("")
            for d in diffs[:50]:
                print("  " + d.line())
                lines.append(f"- {d.line()}")
            if len(diffs) > 50:
                lines.append(f"- and {len(diffs) - 50} more")
            if error:
                print("  " + error.strip().splitlines()[-1] if error.strip() else "  (no message)")
                lines.append(f"- could not run: {error.strip().splitlines()[-1] if error.strip() else 'no message'}")
            lines.append("")
    lines.append("## Not rerun here")
    lines.append("")
    for c in manifest.get("not_rerun", []):
        lines.append(f"- {c['id']}: {c['why']}")
    if args.report:
        args.report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return min(problems, 100)


if __name__ == "__main__":
    sys.exit(main())
