"""Tests run on the repository's real findings and on short inline strings."""

from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

import pytest

from studio import findings, formats, ground, reel, script, voice

ROOT = Path(__file__).resolve().parents[2]

INLINE = """# Notes

### Z. A test heading about rainfall records (confirmed)

- **Hook.** The two records disagree in 3 of 5 areas.
- **Evidence (confirmed).** Both records cover 1998 to 2025; the gap is 12% at most.
- **Unconfirmed.** Whether the gauges were moved.
- **Safety.** Area totals only.

### Y. A second heading (unverified)

Status: [unverified] Only one archive was checked.
"""


def _check_claims():
    spec = importlib.util.spec_from_file_location("check_claims", ROOT / "posts" / "check_claims.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_parse_inline_labels():
    found = findings.parse(INLINE, "notes.md")
    assert [f.key for f in found] == ["Z", "Y"]
    z = found[0]
    assert z.label == "confirmed"
    assert z.title == "A test heading about rainfall records"
    names = {p.name.rstrip("."): p.label for p in z.parts}
    assert names["Hook"] == "confirmed"
    assert names["Unconfirmed"] == "unverified"
    assert found[1].label == "unverified"


def test_repo_findings_parse():
    found = findings.find(ROOT)
    refs = {f.ref for f in found}
    assert "EDITORIAL.md#A" in refs
    assert all(f.label in findings.LABELS for f in found)


def test_script_stays_inside_its_finding():
    finding = findings.get(ROOT, "EDITORIAL.md#A")
    built = script.build(finding)
    assert built.beats
    assert built.problems() == []
    spoken = " ".join(built.spoken())
    assert not ground.AVOID.search(spoken)


def test_grounding_catches_new_numbers_and_topics():
    source = "Sudan got 82% of nothing in 2023."
    assert ground.problems("Sudan got 82% in 2023.", source) == []
    assert any("numbers" in p for p in ground.problems("Sudan got 91% in 2023.", source))
    assert any("number words" in p for p in ground.problems("Two thirds of Sudan.", source))
    assert any("ruled-out" in p for p in ground.problems("Compare Gaza.", source))


def test_ruled_out_sentences_are_dropped():
    text = ("### Q. Coverage (confirmed)\n\n- **Hook.** Khartoum got 0 images in 2023 and 2024. "
            "Gaza got 182 over the same years.\n")
    built = script.build(findings.parse(text, "x.md")[0])
    assert all("Gaza" not in b.text for b in built.beats)


def test_hero_skips_years_and_versions():
    assert script.hero("In 2023, 82% of Sudan got none.") == "82%"
    assert script.hero("Sentinel-1B failed in December 2021.") is None
    assert script.hero("two thirds of Sudan had no image") == "two thirds"


def test_drafts_pass_the_claim_checker(tmp_path):
    built = script.build(findings.get(ROOT, "EDITORIAL.md#M"), commit="abc1234")
    checker = _check_claims()
    for name, text in (("script.md", formats.script_markdown(built)),
                       ("thread.md", formats.thread_markdown(built)),
                       ("newsletter.md", formats.newsletter_markdown(built))):
        path = tmp_path / name
        path.write_text(text)
        assert checker.check(path) == [], name


def test_thread_posts_fit():
    built = script.build(findings.get(ROOT, "EDITORIAL.md#J"))
    assert all(len(p) <= formats.THREAD_LIMIT for p in formats.thread_posts(built)[:-1])


def test_speakable():
    assert voice.speakable("Sentinel-1B saw 82% (UCDP)") == "Sentinel one B saw 82 percent, U C D P"


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
def test_silent_reel_renders(tmp_path):
    built = script.build(findings.get(ROOT, "EDITORIAL.md#M"))
    rendered = reel.render(built, voice.SilentVoice(), tmp_path)
    assert rendered.video.stat().st_size > 10_000
    assert rendered.captions.read_text().startswith("1\n00:00:00,000 --> ")
    assert len(rendered.durations) == len(built.beats) + 2
