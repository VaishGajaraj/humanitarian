"""Match a name read in footage or a caption (Latin letters) to map names (often Cyrillic).

Map names in Ukraine are mostly Ukrainian or Russian in Cyrillic; captions spell them
in English or in one of several transliterations ("Nikolsky", "Nikolskyi",
"Epicenter", "Epitsentr"). Both sides are turned into a rough sound key, then each
word of the query must match the start of some word of the name. Numbers must match
exactly, because "School No. 42" is not school 142.

This is deliberately loose: it is a filter that keeps the true place among a short
list, and every match is shown to the analyst, never trusted on its own.
"""

from __future__ import annotations

import re
from difflib import SequenceMatcher

# Ukrainian and Russian letters to Latin, close to the Ukrainian 2010 national system.
_CYR = {
    "а": "a", "б": "b", "в": "v", "г": "h", "ґ": "g", "д": "d", "е": "e", "є": "ie", "ж": "zh",
    "з": "z", "и": "y", "і": "i", "ї": "i", "й": "i", "к": "k", "л": "l", "м": "m", "н": "n",
    "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "kh", "ц": "ts",
    "ч": "ch", "ш": "sh", "щ": "shch", "ь": "", "ю": "iu", "я": "ia", "ъ": "", "ы": "y", "э": "e",
    "ё": "io", "'": "", "’": "", "ʼ": "",
}

# Spelling differences that do not change the sound much, applied to both sides.
_FOLD = [
    (r"ck", "k"),
    (r"c(?=[eiy])", "ts"),  # English "center" -> "tsenter"
    (r"c", "k"),
    (r"kh", "h"),
    (r"g", "h"),  # Ukrainian г is h, Russian г is g: treat them as one
    (r"w", "v"),
    (r"x", "ks"),
    (r"q", "k"),
    (r"ph", "f"),
    (r"(ii|iy|yi|yy|ij|y)", "i"),  # -skyi / -sky / -skiy / -skij
    (r"j", "i"),
    (r"ou", "u"),
    (r"(.)\1", r"\1"),  # doubled letters
]

# Words that describe the kind of place, not its name. Kinds are handled separately.
STOP = {
    "the", "of", "in", "on", "at", "near", "and", "no", "nr", "number", "n", "im", "imeni",
    "named", "after", "street", "st", "str", "avenue", "ave", "prospekt", "prospect", "pr",
    "boulevard", "blvd", "bulvar", "square", "sq", "ploshcha", "lane", "provulok", "road",
    "rd", "highway", "shose", "vulytsia", "vulitsa", "ulitsa", "ul", "vul", "mall", "centre",
    "center", "shopping", "park", "school", "kindergarten", "bridge", "station", "district",
    "city", "regional", "state", "administration", "building", "church", "market", "plant",
    "factory", "depot", "university", "uni", "institute", "hospital", "stadium", "metro",
    "вулиця", "вул", "проспект", "просп", "бульвар", "площа", "провулок", "улица", "ул",
    "школа", "парк", "міст", "мост", "станція", "ім", "імені", "№", "mist", "most", "depo", "tsentr",
}


def latin(text: str) -> str:
    """Lowercase Latin spelling of any Cyrillic letters in `text`."""
    return "".join(_CYR.get(ch, ch) for ch in text.lower())


def key(word: str) -> str:
    """Rough sound key of one word."""
    w = re.sub(r"[^a-z0-9]", "", latin(word))
    for pat, rep in _FOLD:
        w = re.sub(pat, rep, w)
    return w


def tokens(text: str) -> list[str]:
    """Name words of `text`, as keys, without kind words or stop words."""
    out = []
    for raw in re.findall(r"[^\W_]+", text.lower()):
        if raw in STOP or latin(raw) in STOP:
            continue
        k = key(raw)
        if k and (k.isdigit() or len(k) >= 3):
            out.append(k)
    return out


def _word_match(q: str, n: str) -> bool:
    if q.isdigit() or n.isdigit():
        return q == n
    if n.startswith(q) or q.startswith(n) and len(n) >= 4:
        return True
    # compare with the start of the name word, so endings ("-ogo", "-skyi") count little
    return max(SequenceMatcher(None, q, n[: len(q) + d]).ratio() for d in (0, 1)) >= 0.8


def matches(query: list[str], name: list[str]) -> bool:
    """Every query word matches some word of the name."""
    return bool(query) and all(any(_word_match(q, n) for n in name) for q in query)


def all_names(names: dict | None) -> list[str]:
    """Every spelling Overture gives for one feature: primary, common, and rule values."""
    if not names:
        return []
    out = [names.get("primary")] if names.get("primary") else []
    common = names.get("common") or []
    if isinstance(common, dict):
        common = list(common.items())
    out += [v for _, v in common if v]
    out += [r.get("value") for r in names.get("rules") or [] if r.get("value")]
    return list(dict.fromkeys(out))
