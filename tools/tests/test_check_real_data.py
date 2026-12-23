"""The made-up-data pattern catches the usual spellings and leaves ordinary words alone."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_real_data  # noqa: E402


@pytest.mark.parametrize("text", ["fake_villages.csv", "faked counts", "two fakes", "made up figures",
                                  "made-up figures", "fabricated rows", "a dummy table", "mock results",
                                  "simulated run", "synthetic data"])
def test_made_up_words_are_caught(text):
    assert check_real_data.MADE_UP.search(text)


@pytest.mark.parametrize("text", ["makeup of the sample", "hammock", "Mockett", "the sum of 41 villages"])
def test_ordinary_words_pass(text):
    assert not check_real_data.MADE_UP.search(text)


def test_data_files_scripts_and_captions_are_scanned_anywhere(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    bad = {"aid/data/claims.csv": "id,note\n1,synthetic row\n",
           "posts/drafts/auto/x/captions.srt": "1\n00:00 --> 00:01\nA simulated count.\n",
           ".github/workflows/x.yml": "run: python radar/tests/fixtures/fake_season.py\n"}
    good = {"aid/tests/t.csv": "id,note\n1,synthetic row\n", "aid/data/ok.csv": "id,note\n1,real\n"}
    for name, text in {**bad, **good}.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text, encoding="utf-8")
    found = check_real_data.problems([Path(n) for n in {**bad, **good}])
    assert sorted(line.split(":")[0] for line in found) == sorted(bad)


def test_the_site_and_studio_look_for_the_same_words():
    root = Path(__file__).resolve().parents[2]
    for other in ("site/build.py", "studio/src/studio/ground.py", "posts/check_claims.py"):
        assert check_real_data.MADE_UP.pattern in (root / other).read_text(encoding="utf-8"), other


def test_workflow_pipes_do_not_hide_a_crash():
    """GitHub's default shell has no pipefail, so a workflow that pipes must name bash."""
    piping = 0
    for path in (Path(__file__).resolve().parents[2] / ".github" / "workflows").glob("*.yml"):
        text = path.read_text(encoding="utf-8")
        if "| tee" in text or "| tail" in text:
            piping += 1
            assert "defaults:\n  run:\n    shell: bash\n" in text, path.name
    assert piping
