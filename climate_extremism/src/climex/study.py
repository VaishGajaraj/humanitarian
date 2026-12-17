"""The study design, fixed before any rainfall or gauge value was read.

Every area is a list of Natural Earth first-level regions. Onset years are the years
from which sustained violence by the named armed groups is documented; sources are in
PREREGISTRATION.md. The onset year itself is left out of both periods (a transition
year), so "before" is every season up to onset - 1 and "after" every season from
onset + 1.

A season is named by the year its last month falls in (see hcommon.periods).
"""

from __future__ import annotations

from dataclasses import dataclass

FIRST_YEAR = 1998  # CMORPH-CDR starts on 1 January 1998
LAST_YEAR = 2025


@dataclass(frozen=True)
class Area:
    key: str
    label: str
    members: tuple[tuple[str, str], ...]  # (Natural Earth adm0_a3, region name)
    season: tuple[int, ...]  # months in calendar order of the season


@dataclass(frozen=True)
class Pair:
    treated: str
    control: str
    onset: int
    groups: str


SAHEL_SEASON = (6, 7, 8, 9)
SOMALI_SEASON = (4, 5, 6, 10, 11, 12)  # Gu (April to June) and Deyr (October to December)
LEVANT_SEASON = (11, 12, 1, 2, 3, 4)  # November to April

AREAS = {a.key: a for a in [
    Area("lake_chad", "Lake Chad basin: north-east Nigeria, Diffa, Far North Cameroon, Lac",
         (("NGA", "Borno"), ("NGA", "Yobe"), ("NGA", "Adamawa"), ("NER", "Diffa"),
          ("CMR", "Extrême-Nord"), ("TCD", "Lac")), SAHEL_SEASON),
    Area("mali_north_centre", "Northern and central Mali",
         (("MLI", "Mopti"), ("MLI", "Timbuktu"), ("MLI", "Gao"), ("MLI", "Kidal")), SAHEL_SEASON),
    Area("liptako_east", "Burkina Faso's Sahel and northern provinces, western Niger",
         (("BFA", "Oudalan"), ("BFA", "Séno"), ("BFA", "Soum"), ("BFA", "Yagha"), ("BFA", "Loroum"),
          ("NER", "Tillabéri"), ("NER", "Tahoua")), SAHEL_SEASON),
    Area("sahel_control", "Senegal river valley and southern Mauritania",
         (("SEN", "Louga"), ("SEN", "Matam"), ("SEN", "Saint-Louis"), ("MRT", "Trarza"), ("MRT", "Brakna"),
          ("MRT", "Gorgol"), ("MRT", "Guidimaka"), ("MRT", "Assaba")), SAHEL_SEASON),
    Area("somalia_south", "South and central Somalia",
         (("SOM", "Bakool"), ("SOM", "Banaadir"), ("SOM", "Bay"), ("SOM", "Galguduud"), ("SOM", "Gedo"),
          ("SOM", "Hiiraan"), ("SOM", "Jubbada Dhexe"), ("SOM", "Jubbada Hoose"),
          ("SOM", "Shabeellaha Dhexe"), ("SOM", "Shabeellaha Hoose")), SOMALI_SEASON),
    Area("horn_control", "Somaliland and Djibouti",
         (("SOL", "Somaliland"), ("DJI", "Arta"), ("DJI", "Ali Sabieh"), ("DJI", "Dikhil"),
          ("DJI", "Djibouti"), ("DJI", "Obock"), ("DJI", "Tadjourah")), SOMALI_SEASON),
    Area("euphrates_tigris", "Eastern Syria and north-west Iraq",
         (("SYR", "Ar Raqqah"), ("SYR", "Dayr Az Zawr"), ("SYR", "Hasaka (Al Haksa)"), ("IRQ", "Ninawa"),
          ("IRQ", "Al-Anbar"), ("IRQ", "Sala ad-Din")), LEVANT_SEASON),
    Area("south_iraq_control", "Southern Iraq",
         (("IRQ", "Al-Basrah"), ("IRQ", "Dhi-Qar"), ("IRQ", "Maysan"), ("IRQ", "Al-Muthannia")), LEVANT_SEASON),
]}

PAIRS = [
    Pair("lake_chad", "sahel_control", 2009, "Boko Haram, later ISWAP"),
    Pair("mali_north_centre", "sahel_control", 2012, "MNLA, Ansar Dine, AQIM, MUJAO, later JNIM and ISGS"),
    Pair("liptako_east", "sahel_control", 2015, "Ansarul Islam, JNIM, ISGS"),
    Pair("somalia_south", "horn_control", 2007, "al-Shabaab"),
    Pair("euphrates_tigris", "south_iraq_control", 2014, "Islamic State"),
]


def periods(pair: Pair, years: list[int]) -> tuple[list[int], list[int]]:
    before = [y for y in years if y <= pair.onset - 1]
    after = [y for y in years if y >= pair.onset + 1]
    return before, after


def season_years(area: Area) -> list[int]:
    """Season years with every month inside FIRST_YEAR to LAST_YEAR."""

    crosses = area.season[0] > area.season[-1]
    return list(range(FIRST_YEAR + (1 if crosses else 0), LAST_YEAR + 1))
