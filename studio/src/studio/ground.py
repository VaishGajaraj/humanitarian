"""Keep a draft tied to its finding.

Every number in a draft must appear in the finding it came from; so must every number
word (two thirds, a quarter). Topics the author has ruled out, coordinate pairs and any
mention of made-up data are refused. These checks run on every draft, whether a template
or a language model wrote it.
"""

from __future__ import annotations

import re

# Topics kept out of every draft, at the author's request (17 December 2026).
AVOID = re.compile(r"\b(israel\w*|gaza\w*|palestin\w*|west bank)\b", re.I)
# The same words tools/check_real_data.py looks for.
MADE_UP = re.compile(r"(?<![a-z])(simulat\w*|synthetic\w*|made[- ]up|fake\w*|fabricat\w*|dummy|mock(?:ed|s|ing|_\w+)?)\b", re.I)
PAIR = re.compile(r"(?<![\d.])-?\d{1,2}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}(?![\d.])")
NUMBER = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")
NUMBER_WORDS = re.compile(
    r"\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|"
    r"forty|fifty|hundred|hundreds|thousand|thousands|million|millions|half|halves|third|"
    r"thirds|quarter|quarters|fifth|fifths|tenth|tenths|dozen|once|twice|none|all|every|"
    r"most|majority|nearly)\b", re.I)


def numbers(text: str) -> set[str]:
    """Numbers as written, without thousands commas: '1,115' -> '1115'."""
    out = set()
    for match in NUMBER.finditer(text):
        token = match.group(0).rstrip(",").replace(",", "")
        if token:
            out.add(token)
    return out


def number_words(text: str) -> set[str]:
    return {m.group(0).lower() for m in NUMBER_WORDS.finditer(text)}


def problems(draft: str, source: str) -> list[str]:
    """What in a draft is not backed by its source, or is ruled out."""
    found = []
    extra = sorted(numbers(draft) - numbers(source))
    if extra:
        found.append(f"numbers not in the finding: {', '.join(extra)}")
    words = sorted(number_words(draft) - number_words(source))
    if words:
        found.append(f"number words not in the finding: {', '.join(words)}")
    for pattern, why in ((AVOID, "ruled-out topic"), (PAIR, "coordinate pair"),
                         (MADE_UP, "mentions made-up data")):
        hit = pattern.search(draft)
        if hit:
            found.append(f"{why}: {hit.group(0)!r}")
    return found


def ruled_out(text: str) -> bool:
    return bool(AVOID.search(text) or PAIR.search(text) or MADE_UP.search(text))
