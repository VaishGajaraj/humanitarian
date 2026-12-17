"""Turn a finding into a short script: a hook, a few beats and a status line.

The template takes sentences from the finding itself, in order, so a script says
nothing the finding does not. It drops sentences on ruled-out topics, file paths and
cross-references, notes to the author and anything labelled unverified (a reel has no
room to hedge; the newsletter draft lists those separately).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import ground
from .findings import Finding

REPO_URL = "https://github.com/VaishGajaraj/humanitarian"
ABBREVIATIONS = ("e.g.", "i.e.", "vs.", "St.", "Dr.", "No.", "Jan.", "Feb.", "Mar.", "Apr.",
                 "Jun.", "Jul.", "Aug.", "Sep.", "Sept.", "Oct.", "Nov.", "Dec.", "U.S.", "U.N.")
SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])|;\s+")
WORD_FIGURE = re.compile(r"\b(zero|none|nothing|(?:about|nearly|almost|over|under) half|(?:one|two|three|four) (?:thirds?|quarters?|fifths?|in \w+))\b",
                         re.I)
YEAR = re.compile(r"^(1[89]|20)\d\d$")


def clean(text: str) -> str:
    """Markdown to plain prose: no emphasis, code, links, footnotes or file references."""
    text = re.sub(r"\[\^[^\]]*\]", "", text)                      # footnote refs
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)          # links -> their words
    text = re.sub(r"\s*\[(?:confirmed|likely|unverified)[^\]]*\]", "", text, flags=re.I)
    text = re.sub(r"\s*\([^()]*(?:\.md|\.csv|\.py|/)[^()]*\)", "", text)  # (see foo.md)
    text = re.sub(r"`[^`]*`", "", text)
    text = re.sub(r"\*\*|__|(?<!\w)\*(?!\s)|(?<!\s)\*(?!\w)", "", text)
    text = re.sub(r"\s+([.,;:])", r"\1", text)
    text = re.sub(r"\.{2,}", ".", text)
    return re.sub(r"\s{2,}", " ", text).strip()


def sentences(text: str) -> list[str]:
    protected = text
    for index, abbreviation in enumerate(ABBREVIATIONS):
        protected = protected.replace(abbreviation, f"\x00{index}\x00")
    out = []
    for piece in SPLIT.split(protected):
        for index, abbreviation in enumerate(ABBREVIATIONS):
            piece = piece.replace(f"\x00{index}\x00", abbreviation)
        piece = piece.strip()
        if piece and not piece.endswith((".", "!", "?")):
            piece += "."
        if piece:
            piece = piece[0].upper() + piece[1:]
            out.append(piece)
    return out


def hero(text: str) -> str | None:
    """The number to show large on a card: the first that is not a year or a date."""
    for match in re.finditer(r"(?<![\w.\-])\d[\d,]*(?:\.\d+)?(?:\s?%)?(?![\w])", text):
        token = match.group(0)
        bare = token.replace(",", "").rstrip("%").strip()
        if YEAR.match(bare):
            continue
        after = text[match.end():match.end() + 12]
        before = text[max(0, match.start() - 10):match.start()]
        months = r"(January|February|March|April|May|June|July|August|September|October|November|December)"
        if re.match(rf"\s+{months}", after) or re.search(rf"{months}\s+$", before):
            continue
        return token.replace(" %", "%")
    words = WORD_FIGURE.search(text)
    return words.group(0).lower() if words else None


@dataclass
class Beat:
    text: str
    label: str
    hero: str | None = None


@dataclass
class Script:
    finding: Finding
    title: str
    beats: list[Beat]
    label: str
    commit: str = ""
    notes: list[str] = field(default_factory=list)

    @property
    def source_url(self) -> str:
        ref = self.commit or "main"
        return f"{REPO_URL}/blob/{ref}/{self.finding.path}#L{self.finding.line}"

    @property
    def closing(self) -> str:
        return f"Status: {self.label}. The code and sources are public."

    def spoken(self) -> list[str]:
        return [self.title] + [b.text for b in self.beats] + [self.closing]

    def problems(self) -> list[str]:
        source = self.finding.raw
        found = []
        for text in self.spoken():
            for problem in ground.problems(text, source):
                found.append(f"{text[:50]!r}: {problem}")
        return found


DROP = re.compile(r"^(see [A-Z]\b|source:|status:|the angle for a post|a first version of this finding)"
                  r"|\b(slides|ledger \w+|docs?/|notebook)\)?\.?$", re.I)


def build(finding: Finding, commit: str = "", max_beats: int = 4, max_words: int = 34) -> Script:
    """A script from the finding's own sentences: figures first, in the finding's order."""
    candidates: list[tuple[bool, Beat]] = []
    parts = sorted(finding.claim_parts(), key=lambda p: not p.name.lower().startswith("hook"))
    for part in parts:
        if part.label == "unverified":
            continue
        for sentence in sentences(clean(part.text)):
            if ground.ruled_out(sentence) or DROP.match(sentence):
                continue
            if len(sentence.split()) > max_words or len(sentence.split()) < 6:
                continue
            candidates.append((hero(sentence) is not None, Beat(sentence, part.label, hero(sentence))))
    with_figures = [b for has, b in candidates if has]
    without = [b for has, b in candidates if not has]
    chosen = with_figures[:max_beats]
    if len(chosen) < 3:
        chosen += without[: 3 - len(chosen)]
    order = {id(b): i for i, (_, b) in enumerate(candidates)}
    chosen.sort(key=lambda b: order[id(b)])
    title = clean(finding.title)
    if ground.ruled_out(title):
        title = "A finding from the open data"
    labels = {b.label for b in chosen} or {finding.label}
    label = "confirmed" if labels == {"confirmed"} else ("likely" if "likely" in labels or
                                                         "confirmed" in labels else "unverified")
    notes = [clean(p.text) for p in finding.claim_parts() if p.label == "unverified"]
    return Script(finding=finding, title=title, beats=chosen, label=label, commit=commit,
                  notes=[n for n in notes if not ground.ruled_out(n)])
