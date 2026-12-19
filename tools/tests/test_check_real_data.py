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
