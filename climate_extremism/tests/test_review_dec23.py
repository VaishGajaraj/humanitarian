"""MADE-UP DATA FOR TESTING THE CODE ONLY.

Hand-written events for the faults found in the 23 December 2026 re-review. They
describe no real place or event.
"""

from types import SimpleNamespace

from climex import detectable, study
from climex import events as ev


def test_a_season_without_source_counts_still_counts_for_precision():
    area = study.PAIRS[0].treated
    onset = study.PAIRS[0].onset
    by_season, rain = {}, {}
    for s in study.season_years(study.AREAS[area]):
        sources = None if s == onset + 1 else 2  # one season with no source count at all
        by_season[(area, s)] = [SimpleNamespace(where_prec=1 + 3 * (k % 2), sources=sources) for k in range(12)]
    for pair in study.PAIRS:
        for s in study.season_years(study.AREAS[pair.treated]):
            rain[(pair.treated, s)] = (s % 5) - 2.0
    _, result = ev.question4(by_season, rain)
    after = study.LAST_YEAR - onset
    assert result["H4a"]["area_seasons_used"] == after
    assert result["H4b"]["area_seasons_used"] == after - 1


def test_a_bigger_rise_is_caught_more_often():
    pairs = []
    for pair in study.PAIRS:
        years = study.season_years(study.AREAS[pair.treated])
        gap = {y: 0.2 * ((7 * y + pair.onset) % 11 - 5) / 5 for y in years}
        pairs.append((gap, *study.periods(pair, years)))
    small, large = (detectable.pass_rate(pairs, r, repeats=30, draws=60) for r in (0.0, 0.4))
    assert small < 0.3 and large > 0.9
    assert round(detectable.correlation_for(0.7), 2) == 0.62
