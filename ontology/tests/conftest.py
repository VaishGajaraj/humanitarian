"""The graph is slow to build and the same for every test, so it is built once per run.

Tests get copies: nothing a test does to its graph or its log can reach another test."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from hontology.ingest import ingest
from hontology.store import Store

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def _base():
    return ingest(ROOT)


@pytest.fixture(scope="session")
def _main():
    return Store(ROOT).main()


@pytest.fixture()
def g(_base):
    return _base.copy()


@pytest.fixture()
def store(tmp_path, _main):
    """A store on a copy of the merged log. Its main is a copy of the one built for the run;
    ``rebuild``, ``merge`` and ``check`` still build from the files."""
    home = tmp_path / "ontology"
    (home / "log").mkdir(parents=True)
    shutil.copy(ROOT / "ontology/log/main.jsonl", home / "log/main.jsonl")
    s = Store(ROOT, home)
    s._main = _main.copy()
    return s
