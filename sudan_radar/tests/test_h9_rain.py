"""H9 wetness change from scene dates. Values here are made up for the test."""

import importlib.util
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load():
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("h9_rain", ROOT / "scripts" / "h9_rain.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_scene_date_from_file_name():
    h = _load()
    assert h.scene_date("x/S1A_IW_GRDH_1SDV_20240617T041417_20240617T041446_0_rtc_vv.tif") == date(2024, 6, 17)


def test_wetness_change_uses_scene_pentad_and_the_one_before():
    import pytest

    pytest.importorskip("hcommon")
    h = _load()
    manifest = {"yhrl24-01": {
        "pre": ["S1A_IW_GRDH_1SDV_20240301T041417_x.tif"],
        "post": ["S1A_IW_GRDH_1SDV_20240617T041417_x.tif", "S1A_IW_GRDH_1SDV_20240629T041417_x.tif"],
    }}
    rain = {("yhrl24-01", (2024, 3, 1)): 0.0, ("yhrl24-01", (2024, 2, 6)): 1.0,
            ("yhrl24-01", (2024, 6, 4)): 10.0, ("yhrl24-01", (2024, 6, 3)): 2.0,
            ("yhrl24-01", (2024, 6, 6)): 20.0, ("yhrl24-01", (2024, 6, 5)): 4.0}
    # before: 0 + 1 = 1; after: (10 + 2 + 20 + 4) / 2 = 18
    assert h.wetness_change(manifest, rain) == {"yhrl24-01": 17.0}
