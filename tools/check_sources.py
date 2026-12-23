"""Check that a reading list says where each claim came from.

    python tools/check_sources.py research/reading-list/*.md
    python tools/check_sources.py research/reading-list/*.md --cited research/some-write-up.md

A reading list is any Markdown file with a `## Reading list` section (a folder's
README.md is taken as its index and skipped). Inside it, each
entry starts with a bullet whose first words are in bold (`- **Author (year). Title.**`)
and must carry

- a web address (http or https) that was opened, with the day it was opened written as
  `(opened YYYY-MM-DD`;
- a `- Found:` line (or `- Found (as read):`) saying what the source itself says;
- a `- Bears on us:` line saying how it bears on our work;
- a `- Label:` line that starts with confirmed, likely or unverified.

With `--cited`, every web address in the named files must also appear in an entry of one of
the reading lists, so a write-up cannot lean on a source nobody logged as opened. An address
that appears only in a reachability log or a note does not count.

Works for any research question in the repository: the check knows nothing about the
topic, only about the shape of an entry. The exit code is the number of problems,
capped at 100.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

URL = re.compile(r"https?://[^\s)>\]]+")
OPENED = re.compile(r"\(opened (\d{4}-\d{2}-\d{2})")
LABEL = re.compile(r"^\s+- Label:\s*(confirmed|likely|unverified)\b", re.I)
ENTRY = re.compile(r"^[-*] \*\*")
BULLET = re.compile(r"^[-*+] ")
FOUND = re.compile(r"^\s+- Found( \([^)]*\))?:")
BEARS = re.compile(r"^\s+- Bears on us( \([^)]*\))?:")
SECTION = re.compile(r"^## ")


@dataclass
class Entry:
    path: Path
    line: int
    lines: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    @property
    def title(self) -> str:
        return self.lines[0][:70]


def entries(path: Path, text: str, malformed: list[str] | None = None) -> list[Entry]:
    """The entries of a file's `## Reading list` section, in order. A top-level bullet that
    does not open with bold words is not folded into the entry above it: it is reported
    in ``malformed``, so an entry written in the wrong shape cannot escape the checks."""
    found: list[Entry] = []
    inside = False
    for number, row in enumerate(text.splitlines(), 1):
        if SECTION.match(row):
            inside = row.strip().lower() == "## reading list"
            continue
        if not inside:
            continue
        if ENTRY.match(row):
            found.append(Entry(path, number, [row]))
        elif BULLET.match(row):
            if malformed is not None:
                malformed.append(f"{path}:{number}: a reading-list bullet must open with bold words "
                                 f"(- **Author (year). Title.**): {row[:70]}")
        elif found and row.startswith(" ") and row.strip():
            found[-1].lines.append(row)
        elif found and row.strip() and not row.startswith("#"):
            found[-1].lines.append(row)
    return found


def entry_problems(entry: Entry) -> list[str]:
    where = f"{entry.path}:{entry.line}"
    out: list[str] = []
    if not URL.search(entry.text.split("\n  - ")[0]):
        out.append(f"{where}: no web address in the entry's heading line(s): {entry.title}")
    if not OPENED.search(entry.text):
        out.append(f"{where}: no '(opened YYYY-MM-DD' note: {entry.title}")
    for day in OPENED.findall(entry.text):
        try:
            late = date.fromisoformat(day) > date.today()
        except ValueError:
            late = True
        if late:
            out.append(f"{where}: opened on {day}, which is not a past day: {entry.title}")
    if not any(FOUND.match(row) for row in entry.lines[1:]):
        out.append(f"{where}: no 'Found:' line: {entry.title}")
    if not any(BEARS.match(row) for row in entry.lines[1:]):
        out.append(f"{where}: no 'Bears on us:' line: {entry.title}")
    if not any(LABEL.match(row) for row in entry.lines[1:]):
        out.append(f"{where}: no 'Label:' line starting confirmed, likely or unverified: {entry.title}")
    return out


def normalise(url: str) -> str:
    """Compare addresses without scheme case, host case or a trailing slash or dot."""
    url = url.rstrip(".,;:")
    match = re.match(r"(https?)://([^/]+)(.*)", url, re.I)
    if not match:
        return url
    scheme, host, rest = match.groups()
    return f"{scheme.lower()}://{host.lower()}{rest}".rstrip("/")


def problems(lists: list[Path], cited: list[Path]) -> tuple[list[str], int]:
    found: list[str] = []
    known: set[str] = set()
    count = 0
    for path in lists:
        text = path.read_text(encoding="utf-8")
        if path.name == "README.md":  # an index of reading lists, not one itself; its links log nothing
            continue
        listed = entries(path, text, found)
        if not listed:
            found.append(f"{path}: no entries under a '## Reading list' heading")
        count += len(listed)
        for entry in listed:
            found.extend(entry_problems(entry))
            known.update(normalise(u) for u in URL.findall(entry.text))
    if not count:
        found.append("no reading-list entry in any of the files given")
    for path in cited:
        for number, row in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for url in URL.findall(row):
                if normalise(url) not in known:
                    found.append(f"{path}:{number}: cites an address no reading list logged: {url}")
    return found, count


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("lists", nargs="+", type=Path, help="reading-list Markdown files")
    parser.add_argument("--cited", nargs="*", type=Path, default=[],
                        help="write-ups whose web addresses must all be in a reading list")
    args = parser.parse_args(argv)
    found, count = problems(args.lists, args.cited)
    for line in found:
        print(line)
    print(f"{count} entries in {len(args.lists)} reading lists; {len(found)} problems", file=sys.stderr)
    return min(len(found), 100)


if __name__ == "__main__":
    raise SystemExit(main())
