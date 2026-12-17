"""Quarters, months and seasons.

Two quarter key formats are in use in this repository and both are kept:
gapwatch writes "2022 Q1" (it is stored in resume records and published ledgers), the
flight-tracking ledger writes "2022Q1". ``quarter_key`` writes either.
"""

from __future__ import annotations

from datetime import date

QUARTER_MONTHS = {1: (1, 3), 2: (4, 6), 3: (7, 9), 4: (10, 12)}


def quarter_of(day: str | date) -> int:
    """Quarter (1 to 4) of an ISO day string or a date."""

    month = day.month if isinstance(day, date) else int(str(day)[5:7])
    return (month - 1) // 3 + 1


def quarter_bounds(year: int, quarter: int) -> tuple[date, date]:
    """First and last day of a quarter."""

    first, last = QUARTER_MONTHS[quarter]
    end = date(year + 1, 1, 1) if last == 12 else date(year, last + 1, 1)
    return date(year, first, 1), date.fromordinal(end.toordinal() - 1)


def quarter_key(year: int, quarter: int, sep: str = "") -> str:
    return f"{year}{sep}Q{quarter}"


def parse_quarter_key(key: str) -> tuple[int, int]:
    """Both "2022 Q1" and "2022Q1" read as (2022, 1)."""

    text = key.replace(" ", "")
    year, quarter = text.split("Q")
    return int(year), int(quarter)


def last_finished_quarter(today: date) -> tuple[int, int]:
    quarter = quarter_of(today)
    return (today.year, quarter - 1) if quarter > 1 else (today.year - 1, 4)


def is_finished(year: int, quarter: int, today: date) -> bool:
    return quarter_bounds(year, quarter)[1] < today


def month_index(year: int, month: int, start_year: int) -> int:
    """Months since January of ``start_year`` (January of start_year is 0)."""

    return (year - start_year) * 12 + (month - 1)


def season_months(season_year: int, months: tuple[int, ...]) -> list[tuple[int, int]]:
    """(year, month) pairs of a season that may run over New Year.

    ``months`` is given in calendar order of the season, for example (11, 12, 1, 2, 3, 4)
    for a November to April wet season. A season is named by the year its last month
    falls in, so the 2014 season above runs from November 2013 to April 2014. A season
    that does not cross New Year, such as (6, 7, 8, 9), is all in ``season_year``.
    """

    pairs, year = [], season_year
    for month in reversed(months):
        pairs.append((year, month))
        if month == 1 and len(pairs) < len(months):
            year -= 1
    return list(reversed(pairs))
