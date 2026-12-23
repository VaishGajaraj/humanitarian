"""Check a draft post before anyone reads it: every figure carries a label, every label
is one of the three allowed, and every footnote is both cited and defined.

    python posts/check_claims.py posts/drafts/*.md

Rules, each one a line in the report:

- label:     a paragraph or list item that states a figure (a number that is not a year
             or a day of the month) must carry a label in square brackets that starts
             with confirmed, likely or unverified. A count written like a year ("2000
             homes") cannot be told from one, so write it with a comma ("2,000").
- unknown:   a square-bracketed note in lower case (not a link) that starts with
             another word, such as [simulated].
- made-up:   any mention of a simulation or of synthetic, fake or made-up data. Posts
             report only what real public data shows; made-up data lives in tests.
- source:    a paragraph labelled confirmed must cite a footnote.
- footnote:  a footnote cited but never defined, or defined but never cited.

With `--findings`, for the ledgers' and results' READMEs, only one rule runs:

- finding:   a paragraph or list item whose bold sentence states a figure must carry a label. A
             bold name that ends in a colon, or that opens a list item, is a name, not a
             finding.

Headings, images, footnote definitions, block quotes, tables, the HTML comment at the
top and any paragraph marked `<!-- not a claim -->` (a method or a prediction, not a
finding) are not checked for labels. The exit code is the number of problems (capped at 100),
so CI fails on any.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

LABELS = ("confirmed", "likely", "unverified")
# Also catches fake_villages, faked, "made up", fabricated, dummy and mock data.
MADE_UP = re.compile(r"(?<![a-z])(simulat\w*|synthetic\w*|made[- ]up|fake\w*|fabricat\w*|dummy|mock(?:ed|s|ing|_\w+)?)\b", re.I)
MONTHS = ("January|February|March|April|May|June|July|August|September|October|"
          "November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec")

LABEL = re.compile(r"\[(?!\^)([a-z][^\]\n]*)\](?!\()")
CITE = re.compile(r"\[\^([^\]\s]+)\](?!:)")
DEFINE = re.compile(r"^\[\^([^\]\s]+)\]:", re.M)
COMMENT = re.compile(r"<!--.*?-->", re.S)
LINK_TARGET = re.compile(r"\]\([^)]*\)|`[^`]*`|https?://\S+")
# Not the 1 of Sentinel-1 or the 24 of 2023-24, but the 20 of "fell by -20%".
NUMBER = re.compile(r"(?<![\w.])(?<!\w-)\d[\d,.]*(?:\s?%)?")
ITEM = re.compile(r"^\s*(?:[-*+]|\d+\.)\s")
YEAR = re.compile(r"^(1[89]|20)\d\d$")
DAY = re.compile(rf"^(?:\d{{1,2}})$")


@dataclass
class Problem:
    path: str
    line: int
    rule: str
    text: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.rule}: {self.text}"


def paragraphs(text: str):
    """(first line number, paragraph text) for each block separated by blank lines."""
    start, block = None, []
    for number, line in enumerate(text.split("\n"), 1):
        if line.strip():
            if start is None:
                start = number
            block.append(line)
        elif block:
            yield start, "\n".join(block)
            start, block = None, []
    if block:
        yield start, "\n".join(block)


def claims(text: str):
    """Paragraphs, with a list split into its items, so one item's label cannot cover the rest."""
    for start, paragraph in paragraphs(text):
        if NOT_A_CLAIM in paragraph:
            yield start, paragraph
            continue
        first, block = start, []
        for number, line in enumerate(paragraph.split("\n"), start):
            if block and ITEM.match(line):
                yield first, "\n".join(block)
                first, block = number, []
            block.append(line)
        yield first, "\n".join(block)


def _blank_comments(text: str) -> str:
    """Drop HTML comments but keep line numbers."""
    return COMMENT.sub(lambda m: m.group(0) if m.group(0) == NOT_A_CLAIM
                       else "\n" * m.group(0).count("\n"), text)


def figures(paragraph: str) -> list[str]:
    """Numbers stated as facts: not years, not days of a named month, not footnote or
    list markers, not inside links or code."""
    body = LINK_TARGET.sub(" ", paragraph)
    body = re.sub(r"\[\^[^\]]*\]", " ", body)
    body = re.sub(r"^\s*\d+\.\s", " ", body, flags=re.M)  # numbered list markers
    body = re.sub(rf"\b\d{{1,2}}\s+(?:{MONTHS})\b", " ", body)  # 15 April
    body = re.sub(rf"\b(?:{MONTHS})\s+\d{{1,2}}\b", " ", body)  # April 15
    body = re.sub(r"\b(?:no\.|No\.|number|part|step|entry|entries|finding|post|PR|#)\s*\d+", " ", body)
    found = []
    for match in NUMBER.finditer(body):
        token = match.group(0).rstrip(".,")
        if YEAR.match(token):
            continue
        found.append(token)
    return found


NOT_A_CLAIM = "<!-- not a claim -->"


def skip(paragraph: str) -> bool:
    first = paragraph.lstrip()
    return (NOT_A_CLAIM in paragraph or first.startswith("![") or first.startswith("#") or first.startswith(">") or first.startswith("|")
            or DEFINE.match(first) is not None or first.startswith("*Field Test"))


def check(path: Path) -> list[Problem]:
    raw = path.read_text(encoding="utf-8")
    text = _blank_comments(raw)
    problems: list[Problem] = []
    body_text = DEFINE.split(text)[0] if DEFINE.search(text) else text
    for number, row in enumerate(raw.splitlines(), 1):
        hit = MADE_UP.search(row)
        if hit:
            problems.append(Problem(str(path), number, "made-up", f"{hit.group(0)!r}: {row.strip()[:70]!r}"))
    for line, paragraph in claims(text):
        if skip(paragraph):
            continue
        labels = [m.group(1).strip() for m in LABEL.finditer(paragraph)]
        good = [l for l in labels if l.split()[0].strip(",;:").lower() in LABELS]
        for label in labels:
            if label.split()[0].strip(",;:").lower() not in LABELS:
                problems.append(Problem(str(path), line, "unknown", f"[{label}]"))
        stated = figures(paragraph)
        if stated and not good:
            problems.append(Problem(str(path), line, "label",
                                    f"figures {', '.join(stated[:4])} with no label: {paragraph[:70]!r}"))
        if any(l.lower().startswith("confirmed") for l in good) and not CITE.search(paragraph):
            problems.append(Problem(str(path), line, "source",
                                    f"confirmed with no footnote: {paragraph[:70]!r}"))
    cited = set(CITE.findall(body_text))
    defined = set(DEFINE.findall(text))
    for name in sorted(cited - defined):
        problems.append(Problem(str(path), 0, "footnote", f"[^{name}] cited, never defined"))
    for name in sorted(defined - cited):
        problems.append(Problem(str(path), 0, "footnote", f"[^{name}] defined, never cited"))
    return problems


BOLD = re.compile(r"\*\*(.+?)\*\*", re.S)


def _is_item_name(paragraph: str, bold: str) -> bool:
    """True when the bold text opens a list item as its name: followed by a colon or a
    dash ("- **Libya (2024 Q3)**: ..."), or short enough to be a heading (six words or
    fewer, "- **Sentinel-1 priority after 1B (item 18).** ..."). A longer bold sentence
    opening an item ("- **Sudan's worst quarter left 91% of its land dark.**") is a
    finding."""
    opens = r"^\s*(?:[-*]|\d+\.)\s+\*\*" + re.escape(bold) + r"\*\*"
    if re.search(opens + r"\s*[:\u2013\u2014-]", paragraph, flags=re.M):
        return True
    return re.search(opens, paragraph, flags=re.M) is not None and len(bold.split()) <= 6


def check_findings(path: Path) -> list[Problem]:
    """The headline rule for READMEs: bold findings with figures carry a label."""
    text = _blank_comments(path.read_text(encoding="utf-8"))
    problems = []
    for line, paragraph in claims(text):
        if skip(paragraph):
            continue
        # A list item's bold name ("- **Sudan:** ...") is a name, not a finding; a bold
        # sentence that opens a list item is still a finding and needs its label.
        bold = [b for b in BOLD.findall(paragraph) if figures(b) and not b.rstrip().endswith(":")
                and not _is_item_name(paragraph, b)]
        labels = [m.group(1).strip() for m in LABEL.finditer(paragraph)]
        if bold and not any(l.split()[0].strip(",;:").lower() in LABELS for l in labels):
            problems.append(Problem(str(path), line, "finding",
                                    f"bold figure with no label: {' '.join(bold[0].split())[:70]!r}"))
    return problems


def main(argv: list[str]) -> int:
    findings = "--findings" in argv
    argv = [a for a in argv if a != "--findings"]
    paths = [Path(a) for a in argv] or sorted(Path(__file__).parent.glob("drafts/**/*.md"))
    problems = [p for path in paths for p in (check_findings(path) if findings else check(path))]
    for problem in problems:
        print(problem)
    print(f"{len(problems)} problem(s) in {len(paths)} draft(s)")
    return min(len(problems), 100)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
