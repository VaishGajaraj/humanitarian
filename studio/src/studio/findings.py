"""Read lettered findings out of the repository's markdown.

A finding is a section whose heading is a letter, a full stop and a title, at level 2 or
3, for example ``## K. Crisis countries are almost never measurable (confirmed)`` in a
``FINDINGS.md`` or ``### A. Two years without radar ...`` in ``EDITORIAL.md``. The
section runs to the next heading at the same level or higher.

Each section is split into parts: list items and paragraphs. Every part gets one of the
repository's three labels (confirmed, likely, unverified), in this order of preference:

1. the part's own label, from its bold name (``**Evidence (confirmed).**``), a
   bracketed label in its text (``[confirmed for this archive]``) or a name that says
   ``Unconfirmed``;
2. for a part named Hook or Evidence, the section's label;
3. for any other part, ``likely`` when the section is confirmed (an unlabelled part is
   usually interpretation), else the section's label.

The section's label comes from the heading's parenthesis, else the first label in the
body, else ``unverified``. Parts named Safety or Use are notes to the author, not
claims, and are kept out of drafts.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

LABELS = ("confirmed", "likely", "unverified")
HEADING = re.compile(r"^(#{2,3}) ([A-Z]{1,2})\. (.+?)\s*$")
ANY_HEADING = re.compile(r"^(#{1,6}) ")
BULLET = re.compile(r"^- ")
BOLD_NAME = re.compile(r"^\*\*(.+?)\*\*\s*")
BRACKET = re.compile(r"\[(?!\^)([a-z][^\]\n]*)\](?!\()")
PAREN = re.compile(r"\(([^()]*)\)")
NOTES = {"safety", "use"}

# The files that hold findings, as git globs. Others can be passed by path.
DEFAULT_SOURCES = ("EDITORIAL.md", "*/results/FINDINGS.md", "*/*/FINDINGS.md", "FINDINGS.md")


def label_word(text: str) -> str | None:
    """The label a phrase states, if any: 'confirmed for UCDP' -> confirmed."""
    lowered = text.lower()
    if re.search(r"\b(unconfirmed|unverified|exploratory|not pre-registered)\b", lowered):
        return "unverified"
    if re.search(r"\bconfirmed\b", lowered):
        return "confirmed"
    if re.search(r"\blikely\b", lowered):
        return "likely"
    return None


def first_label(text: str) -> str | None:
    for match in BRACKET.finditer(text):
        word = match.group(1).split()[0].strip(",;:").lower()
        if word in LABELS:
            return word
    return None


@dataclass
class Part:
    name: str
    text: str
    label: str

    @property
    def is_note(self) -> bool:
        return self.name.lower().rstrip(".:").split(" (")[0].strip() in NOTES


@dataclass
class Finding:
    path: str
    key: str
    title: str
    label: str
    parts: list[Part] = field(default_factory=list)
    raw: str = ""
    line: int = 0

    @property
    def ref(self) -> str:
        return f"{self.path}#{self.key}"

    @property
    def digest(self) -> str:
        return hashlib.sha256(self.raw.encode("utf-8")).hexdigest()[:16]

    @property
    def slug(self) -> str:
        words = re.sub(r"[^a-z0-9]+", "-", self.title.lower()).strip("-").split("-")
        return "-".join(words[:8])

    def claim_parts(self) -> list[Part]:
        return [p for p in self.parts if not p.is_note]


def _blocks(body: str) -> list[str]:
    """List items and paragraphs, each joined onto one line."""
    blocks: list[list[str]] = []
    for line in body.split("\n"):
        stripped = line.strip()
        if not stripped:
            blocks.append([])
            continue
        if BULLET.match(line) or not blocks or not blocks[-1]:
            blocks.append([stripped])
        else:
            blocks[-1].append(stripped)
    return [" ".join(b) for b in blocks if b]


def _part(block: str, section_label: str) -> Part:
    text = block[2:] if block.startswith("- ") else block
    name = ""
    match = BOLD_NAME.match(text)
    if match:
        name = match.group(1).strip()
        text = text[match.end():]
    own = None
    if name:
        own = label_word(name)
    if own is None:
        own = first_label(text)
    if own is None:
        bare = name.lower().rstrip(".:")
        if bare.startswith(("hook", "evidence")):
            own = section_label
        elif section_label == "confirmed":
            own = "likely"
        else:
            own = section_label
    return Part(name=name, text=text.strip(), label=own)


def _title_and_label(title: str) -> tuple[str, str | None]:
    tail = re.search(r"\s*\(([^()]*)\)\s*$", title)
    if tail and label_word(tail.group(1)):
        return title[: tail.start()].strip(), label_word(tail.group(1))
    return title.strip(), None


def parse(text: str, path: str) -> list[Finding]:
    lines = text.split("\n")
    found: list[Finding] = []
    index = 0
    while index < len(lines):
        match = HEADING.match(lines[index])
        if not match:
            index += 1
            continue
        level = len(match.group(1))
        end = index + 1
        while end < len(lines):
            other = ANY_HEADING.match(lines[end])
            if other and len(other.group(1)) <= level:
                break
            end += 1
        body = "\n".join(lines[index + 1:end]).strip()
        title, heading_label = _title_and_label(match.group(3))
        section_label = heading_label
        if section_label is None:
            for block in _blocks(body):
                name = BOLD_NAME.match(block[2:] if block.startswith("- ") else block)
                section_label = (label_word(name.group(1)) if name else None) or first_label(block)
                if section_label:
                    break
        if section_label == "unverified" and heading_label is None:
            # an "Unconfirmed" list item does not make the whole section unverified
            labelled = [first_label(b) for b in _blocks(body)]
            named = [label_word(m.group(1)) for b in _blocks(body)
                     if (m := BOLD_NAME.match(b[2:] if b.startswith("- ") else b))]
            better = [l for l in labelled + named if l in ("confirmed", "likely")]
            section_label = better[0] if better else "unverified"
        section_label = section_label or "unverified"
        finding = Finding(path=path, key=match.group(2), title=title, label=section_label,
                          raw="\n".join(lines[index:end]).strip(), line=index + 1)
        finding.parts = [_part(b, section_label) for b in _blocks(body)]
        found.append(finding)
        index = end
    return found


def read(path: Path, root: Path | None = None) -> list[Finding]:
    rel = path.relative_to(root).as_posix() if root else path.as_posix()
    return parse(path.read_text(encoding="utf-8"), rel)


def find(root: Path | str, sources: tuple[str, ...] = DEFAULT_SOURCES) -> list[Finding]:
    root = Path(root)
    seen: set[Path] = set()
    out: list[Finding] = []
    for pattern in sources:
        for path in sorted(root.glob(pattern)):
            if path in seen or "drafts" in path.parts:
                continue
            seen.add(path)
            out.extend(read(path, root))
    return out


def get(root: Path | str, ref: str) -> Finding:
    """A finding by 'path#KEY', for example 'EDITORIAL.md#A'."""
    root = Path(root)
    path, _, key = ref.partition("#")
    for finding in read(root / path, root):
        if finding.key == key:
            return finding
    raise KeyError(f"no finding {key!r} in {path}")
