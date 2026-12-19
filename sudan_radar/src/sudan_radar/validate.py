"""Score radar change against published ground truth.

The question is plain: given settlements a monitor reported as burned and nearby
settlements with no reported damage, does the radar score separate them? The answer
is reported overall and split by season, because the rainy season is where radar
would add the most over optical and thermal sensors.

Results here are per event and stay local. ``public_summary`` produces the only
shareable view: counts and rates, with no event ids or place names.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from .events import EventKind, GroundTruthEvent
from .guardrails import assert_public_safe


@dataclass(frozen=True)
class Metrics:
    n_burned: int
    n_control: int
    auc: float  # chance that a burned site scores higher than a control site
    detection_rate: float  # share of burned sites above the threshold
    false_alarm_rate: float  # share of control sites above the threshold
    threshold: float


def roc_auc(positive: Sequence[float], negative: Sequence[float]) -> float:
    """Area under the ROC curve via the Mann-Whitney statistic; ties count half."""

    if not positive or not negative:
        return float("nan")
    wins = 0.0
    for p in positive:
        for n in negative:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return wins / (len(positive) * len(negative))


def auc_interval(
    positive: Sequence[float], negative: Sequence[float], *, resamples: int = 2000, seed: int = 7,
    level: float = 0.95,
) -> tuple[float, float]:
    """Bootstrap interval for ``roc_auc``: each group resampled with replacement on its own.

    Seed and resample count default to the ones the pre-registration uses (7, 2000).
    """

    if not positive or not negative:
        return (float("nan"), float("nan"))
    import random

    rng = random.Random(seed)
    values = sorted(
        roc_auc([rng.choice(positive) for _ in positive], [rng.choice(negative) for _ in negative])
        for _ in range(resamples)
    )
    tail = (1.0 - level) / 2.0
    return values[int(tail * resamples)], values[int((1.0 - tail) * resamples) - 1]


def evaluate(
    events: Sequence[GroundTruthEvent],
    scores: Mapping[str, float],
    *,
    threshold: float,
) -> Metrics:
    """Compare scores for burned and control events. Events with no score are skipped."""

    burned = _scores_for(events, scores, EventKind.BURNED)
    control = _scores_for(events, scores, EventKind.CONTROL)
    return Metrics(
        n_burned=len(burned),
        n_control=len(control),
        auc=roc_auc(burned, control),
        detection_rate=_share_above(burned, threshold),
        false_alarm_rate=_share_above(control, threshold),
        threshold=threshold,
    )


def evaluate_by_season(
    events: Sequence[GroundTruthEvent],
    scores: Mapping[str, float],
    *,
    threshold: float,
) -> dict[str, Metrics]:
    rainy = [event for event in events if event.rainy_season]
    dry = [event for event in events if not event.rainy_season]
    return {
        "all": evaluate(events, scores, threshold=threshold),
        "rainy_season": evaluate(rainy, scores, threshold=threshold),
        "dry_season": evaluate(dry, scores, threshold=threshold),
    }


def public_summary(results: Mapping[str, Metrics], *, sensor: str, min_group: int = 5) -> dict:
    """The only shareable form of the results.

    Groups smaller than ``min_group`` are withheld, since a rate over two or three
    villages says more about those villages than about the method.
    """

    summary: dict[str, object] = {"sensor": sensor, "groups": {}}
    groups: dict[str, object] = {}
    for name, metrics in results.items():
        if min(metrics.n_burned, metrics.n_control) < min_group:
            groups[name] = {"withheld": f"fewer than {min_group} sites in a class"}
            continue
        groups[name] = {
            "n_burned": metrics.n_burned,
            "n_control": metrics.n_control,
            "auc": _round(metrics.auc),
            "detection_rate": _round(metrics.detection_rate),
            "false_alarm_rate": _round(metrics.false_alarm_rate),
        }
    summary["groups"] = groups
    assert_public_safe(summary)
    return summary


def _scores_for(events: Sequence[GroundTruthEvent], scores: Mapping[str, float], kind: EventKind) -> list[float]:
    values = []
    for event in events:
        if event.kind is not kind:
            continue
        score = scores.get(event.event_id)
        if score is None or math.isnan(score):
            continue
        values.append(float(score))
    return values


def _share_above(values: Sequence[float], threshold: float) -> float:
    if not values:
        return float("nan")
    return sum(value > threshold for value in values) / len(values)


def _round(value: float) -> float | None:
    return None if math.isnan(value) else round(value, 3)
