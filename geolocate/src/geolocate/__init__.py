"""Clue-based geolocation over open map data (Overture Maps).

Reusable parts, each usable on its own:

- `OpenMap`: map features for an area, by clue kind or by name (api.py)
- `parse`: clue kinds and names from a written description (textclues.py)
- `name_matches`: does a Latin-letter name match a map name in Cyrillic (names.py)
- `ALL_KINDS`: the clue kinds and the Overture rule behind each (features.py)
- `ClipReader`, `Calibration`: clue kinds and a likely country read from a photo
  with an open CLIP model (imageclues.py; torch and transformers are optional extras)
"""

from .api import OpenMap
from .features import ALL_KINDS, PHYSICAL, SIGNED
from .imageclues import KIND_PROMPTS, Calibration, ClipReader
from .names import matches as _matches
from .names import tokens as _tokens
from .textclues import Clues, parse

__version__ = "0.2.0"


def name_matches(query: str, name: str) -> bool:
    """True if every name word of `query` matches a word of `name`, across scripts and spellings."""
    return _matches(_tokens(query), _tokens(name))


__all__ = [
    "OpenMap",
    "ALL_KINDS",
    "PHYSICAL",
    "SIGNED",
    "Clues",
    "parse",
    "name_matches",
    "ClipReader",
    "Calibration",
    "KIND_PROMPTS",
]
