"""Read clues from a written description of footage ("Damage at Nikolsky Mall after strike").

This is the step a person does when they watch a video: name what can be seen. Here
it is done on text, so it can be tested on the captions that verification teams
wrote for footage they had already placed. It returns two things:

- kinds: clue kinds from a fixed word list ("school", "tram depot", "bridge").
- names: proper names that may appear on a map (a mall, a street, a numbered school),
  each with the kind it was attached to, if any.

The word list was written once, after reading about a hundred captions from the
test set, and then frozen before the test was run (see results/README.md).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .names import tokens

# (pattern, kind). Case-insensitive, whole words.
KIND_WORDS: list[tuple[str, str]] = [
    (r"schools?|lyceum|gymnasium|kindergartens?|nursery|preschool", "school"),
    (r"universit(y|ies)|uni|institute|faculty|campus|academy|college", "university"),
    (r"hospitals?|clinic|maternity", "hospital"),
    (r"pharmacy|chemist", "pharmacy"),
    (r"supermarket|grocery|hypermarket", "supermarket"),
    (r"malls?|shopping (centre|center|complex)", "shopping_mall"),
    (r"market(place)?", "market"),
    (r"bridges?", "bridge"),
    (r"tram(way)?s?|tram depot", "tram"),
    (r"railway|railroad|train|trains|rail", "railway"),
    (r"(bus|railway|train|metro) station", "station"),
    (r"park", "park"),
    (r"playground", "playground"),
    (r"church|cathedral|mosque|synagogue|monastery", "place_of_worship"),
    (r"cemetery|graveyard", "cemetery"),
    (r"river|lake|pond|reservoir|embankment", "water_body"),
    (r"stadium|sports complex|swimming|football pitch", "sports_pitch"),
    (r"garages", "garage_rows"),
    (r"factory|plant|industrial|zavod|works", "industrial"),
    (r"(petrol|gas|fuel|filling) station", "fuel_station"),
    (r"hotel", "hotel"),
    (r"bank", "bank"),
    (r"administration|government building|city council|city hall|town hall|council building", "government"),
    (r"post office|nova poshta|ukrposhta", "post_office"),
    (r"police", "police_station"),
    (r"museum", "museum"),
    (r"theat(re|er)|opera house", "theatre"),
    (r"substation", "substation"),
    (r"power lines?", "power_line"),
    (r"tv tower|television tower|radio tower", "comm_tower"),
    (r"highway|ring road", "major_road"),
    (r"monument|memorial", "monument"),
]
_KIND_RES = [(re.compile(rf"\b({p})\b", re.I), k) for p, k in KIND_WORDS]
_NOT_PARK = re.compile(r"\b(car park|parking|parked)\b", re.I)
_NOT_BANK = re.compile(r"\briver ?bank|\bbank of the\b", re.I)

# Words after a name that say what kind of named thing it is.
SUFFIX_KIND = {
    "street": None, "st": None, "avenue": None, "ave": None, "boulevard": None, "blvd": None,
    "square": None, "lane": None, "prospekt": None, "prospect": None, "highway": None,
    "mall": "shopping_mall", "park": "park", "depot": "tram", "bridge": "bridge",
    "market": "market", "hotel": "hotel", "church": "place_of_worship",
    "cathedral": "place_of_worship", "stadium": "sports_pitch", "plant": None, "factory": None,
}
# A name followed by one of these is an area, not a place within 150 m: skip it.
AREA_WORDS = {"district", "area", "neighbourhood", "neighborhood", "oblast", "region", "raion", "microdistrict"}

# Capitalised words that are not map names of a single place.
CAPSTOP = {
    # countries, cities and regions in the captions
    "ukraine", "ukrainian", "ukrainians", "russia", "russian", "russians", "kharkiv", "kharkov",
    "kyiv", "kiev", "mykolaiv", "nikolaev", "nikolayev", "donetsk", "mariupol", "izyum", "bucha",
    "irpin", "kherson", "zaporizhzhia", "odesa", "odessa", "chernihiv", "sumy", "belarus",
    # caption words
    "image", "images", "video", "videos", "photo", "photos", "cctv", "mlrs", "graphic", "footage",
    "source", "scene", "warning", "part", "day", "night", "telegram", "twitter", "dashcam",
    "geolocated", "reportedly", "alleged", "allegedly", "aftermath", "damage", "damaged",
    "destruction", "destroyed", "shelling", "shelled", "strike", "strikes", "fire", "civilian",
    "civilians", "casualty", "casualties", "multiple", "residential", "missile", "rocket", "drone",
    "cruise", "heavy", "dead", "deceased", "bodies", "body", "intercepted", "dramatic", "crater",
    "attack", "bombing", "explosion", "building", "buildings", "car", "cars", "the", "a", "an",
    "after", "at", "in", "on", "of", "and", "with", "near", "two", "three", "one", "multiple",
    "outcome", "consequences", "large", "widespread", "widescale", "artillery", "impact",
    "school", "kindergarten", "hospital", "bridge", "park", "mall", "street", "no", "number",
    # weapons
    "grad", "smerch", "uragan", "tochka", "tochka-u", "kalibr", "iskander", "shahed", "geran",
    "kh-101", "kh-22", "s-300", "tos-1", "bm-21", "bm-27", "bm-30",
    # months
    "january", "february", "march", "april", "may", "june", "july", "august", "september",
    "october", "november", "december",
}

_NUMBERED = re.compile(
    r"\b(school|kindergarten|lyceum|gymnasium|hospital)s?\s*(?:no\.?|nr\.?|number|num\.?|№|#)?\s*(\d{1,4})\b", re.I
)
_WORD = re.compile(r"[A-Za-zА-Яа-яІіЇїЄєҐґ][\w'’.-]*")


@dataclass
class Clues:
    kinds: list[str] = field(default_factory=list)
    names: list[tuple[str, str | None]] = field(default_factory=list)  # (name, kind or None)

    def __bool__(self) -> bool:
        return bool(self.kinds or self.names)


def parse(text: str) -> Clues:
    out = Clues()
    for rx, kind in _KIND_RES:
        if not rx.search(text):
            continue
        if kind == "park" and not rx.search(_NOT_PARK.sub(" ", text)):
            continue
        if kind == "bank" and _NOT_BANK.search(text):
            continue
        if kind == "railway" and re.search(r"\bstation\b", text, re.I) and not re.search(r"\b(railway|rail|train)s?\b(?! station)", text, re.I):
            continue
        if kind not in out.kinds:
            out.kinds.append(kind)

    for m in _NUMBERED.finditer(text):
        kind = "hospital" if m.group(1).lower() == "hospital" else "school"
        out.names.append((m.group(2), kind))

    words = list(_WORD.finditer(text))
    i = 0
    while i < len(words):
        w = words[i].group(0).strip(".")
        if not w[:1].isupper() or w.lower() in CAPSTOP:
            i += 1
            continue
        j = i
        run = []
        while j < len(words):
            wj = words[j].group(0).strip(".")
            gap = text[words[j - 1].end() : words[j].start()] if j > i else ""
            if j > i and not re.fullmatch(r"\s+", gap):
                break
            if not wj[:1].isupper() or wj.lower() in CAPSTOP or wj.lower() in SUFFIX_KIND or wj.lower() in AREA_WORDS:
                break
            run.append(wj)
            j += 1
        nxt = words[j].group(0).strip(".").lower() if j < len(words) else ""
        sentence_start = i == 0 or re.search(r"[.!?:]\s*$", text[: words[i].start()])
        if run and nxt not in AREA_WORDS:
            if nxt in SUFFIX_KIND:
                out.names.append((" ".join(run) + " " + nxt, SUFFIX_KIND[nxt]))
                j += 1
            elif not sentence_start or len(run) >= 2:
                out.names.append((" ".join(run), None))
        i = max(j, i + 1)
    # one entry per name
    seen, names = set(), []
    for n in out.names:
        if n not in seen and tokens(n[0]):  # skip names made only of kind words
            seen.add(n)
            names.append(n)
    out.names = names
    return out
