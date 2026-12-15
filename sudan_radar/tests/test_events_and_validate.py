import json
from datetime import date

import pytest

from sudan_radar.events import EventKind, GroundTruthEvent, load_events, load_local_aois
from sudan_radar.guardrails import ClaimLabel, UnsafeOutputError
from sudan_radar.validate import evaluate, evaluate_by_season, public_summary, roc_auc

HEADER = "event_id,kind,source_org,source_url,state,locality,window_start,window_end,label\n"


def _event(event_id, kind, start, end):
    return GroundTruthEvent(
        event_id=event_id,
        kind=kind,
        source_org="Example Monitor",
        source_url="https://example.org/report",
        state="Example State",
        locality="Example Locality",
        window_start=start,
        window_end=end,
        label=ClaimLabel.CONFIRMED,
    )


def test_load_events_reads_public_table(tmp_path):
    path = tmp_path / "events.csv"
    path.write_text(
        HEADER + "e1,burned,Example Monitor,https://example.org/r,Example State,Example Locality,"
        "2026-06-20,2026-07-04,confirmed\n",
        encoding="utf-8",
    )
    [event] = load_events(path)
    assert event.kind is EventKind.BURNED
    assert event.rainy_season


def test_load_events_rejects_location_columns(tmp_path):
    path = tmp_path / "events.csv"
    path.write_text(HEADER.strip() + ",lat\n", encoding="utf-8")
    with pytest.raises(ValueError, match="not allowed"):
        load_events(path)


def test_event_rejects_coordinates_hidden_in_text():
    with pytest.raises(UnsafeOutputError):
        GroundTruthEvent(
            event_id="e1",
            kind=EventKind.BURNED,
            source_org="Example Monitor",
            source_url="https://example.org/r",
            state="Example State",
            locality="near 12.34, 23.45",
            window_start=date(2026, 1, 1),
            window_end=date(2026, 1, 2),
            label=ClaimLabel.LIKELY,
        )


def test_rainy_season_spans_months():
    assert _event("a", EventKind.BURNED, date(2026, 5, 25), date(2026, 6, 2)).rainy_season
    assert not _event("b", EventKind.BURNED, date(2026, 10, 1), date(2027, 3, 1)).rainy_season


def test_local_aois_must_live_under_local(tmp_path):
    collection = {"type": "FeatureCollection", "features": []}
    outside = tmp_path / "aois.geojson"
    outside.write_text(json.dumps(collection), encoding="utf-8")
    with pytest.raises(PermissionError):
        load_local_aois(outside)
    inside = tmp_path / "local" / "aois.geojson"
    inside.parent.mkdir()
    inside.write_text(json.dumps(collection), encoding="utf-8")
    assert load_local_aois(inside) == {}


def test_roc_auc_basic_cases():
    assert roc_auc([3, 4], [1, 2]) == 1.0
    assert roc_auc([1, 2], [3, 4]) == 0.0
    assert roc_auc([1], [1]) == 0.5


def test_evaluate_and_public_summary():
    events = [_event(f"b{i}", EventKind.BURNED, date(2026, 7, 1), date(2026, 7, 13)) for i in range(6)]
    events += [_event(f"c{i}", EventKind.CONTROL, date(2026, 7, 1), date(2026, 7, 13)) for i in range(6)]
    scores = {f"b{i}": 5.0 + i for i in range(6)} | {f"c{i}": 1.0 + i * 0.1 for i in range(6)}

    metrics = evaluate(events, scores, threshold=3.0)
    assert metrics.auc == 1.0
    assert metrics.detection_rate == 1.0
    assert metrics.false_alarm_rate == 0.0

    summary = public_summary(evaluate_by_season(events, scores, threshold=3.0), sensor="sentinel-1")
    assert summary["groups"]["rainy_season"]["auc"] == 1.0
    assert "withheld" in summary["groups"]["dry_season"]
    assert "b0" not in json.dumps(summary)
