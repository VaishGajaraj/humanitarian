import pytest

from sudan_radar.guardrails import (
    ClaimLabel,
    UnsafeOutputError,
    assert_public_safe,
    public_wording,
    scan_text,
)


def test_claim_label_parses_and_rejects():
    assert ClaimLabel.parse(" Confirmed ") is ClaimLabel.CONFIRMED
    with pytest.raises(ValueError):
        ClaimLabel.parse("probably")


@pytest.mark.parametrize(
    "text",
    [
        "site at 12.34, 23.45",
        "12.345;-7.891",
        "POLYGON((0 0, 1 1))",
        '{"type": "Point", "coordinates": [1, 2]}',
        "13°37'12\"N",
        "https://maps.example/@12.345,23.456,15z",
    ],
)
def test_scan_text_flags_locations(text):
    findings = scan_text(text)
    assert findings
    # The excerpt is masked so reports never repeat the location.
    assert not any(ch.isdigit() for ch in findings[0].excerpt)


@pytest.mark.parametrize(
    "text",
    [
        "North Darfur, El Fasher locality",
        "AUC 0.81 over 41 sites",
        "version 1.2 released 2026-11-06",
        "detection rate 0.75 and false alarms 0.10",
        "np.random.normal(0.25, 0.05)",
        "ratio 250.50, 300.75",
    ],
)
def test_scan_text_allows_ordinary_numbers(text):
    assert scan_text(text) == []


def test_assert_public_safe_rejects_location_keys_and_values():
    with pytest.raises(UnsafeOutputError):
        assert_public_safe({"state": "North Darfur", "lat": 1.0})
    with pytest.raises(UnsafeOutputError):
        assert_public_safe({"notes": ["fine", {"where": "12.34, 23.45"}]})
    assert_public_safe({"state": "North Darfur", "groups": {"all": {"auc": 0.8}}})


def test_public_wording_never_attributes_cause():
    text = public_wording(True, ClaimLabel.LIKELY)
    assert "cause not determined" in text
    assert "likely" in text


def test_scan_text_ignores_code_named_polygon():
    assert scan_text('return "POLYGON" + polygon(coords)') == []


# Made-up positions in the open South Atlantic.
@pytest.mark.parametrize(
    "text",
    [
        "-20.123\t-10.456",  # tab-separated
        "-20.12 -10.45",  # space-separated
        '    "lat": -20.1234,',  # pretty-printed JSON, one number per line
        "lon: -10.4567",
        "<coordinates>-10.45,-20.12,0</coordinates>",
        "20.1234 S, 10.4567 W",  # compass letters after the numbers
        "20.12S 10.45W",
        "20.12° S, 10.45° W",
        "S20.12 W10.45",  # compass letters before the numbers
        "lat 20.12 lon 10.45",  # a space in place of the colon
    ],
)
def test_scan_text_catches_other_coordinate_layouts(text):
    assert scan_text(text)


def test_assert_public_safe_rejects_numeric_positions():
    with pytest.raises(UnsafeOutputError):
        assert_public_safe({"centre": [-20.123, -10.456]})
    with pytest.raises(UnsafeOutputError):
        assert_public_safe({"site": {"x": -20.123, "y": -10.456}})
    # shares, AUCs and whole counts are not positions
    assert_public_safe({"auc": [0.21, 0.36], "counts": [23, 41], "share": [12.5, 40.0]})
