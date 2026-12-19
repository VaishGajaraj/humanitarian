import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
# Synthetic swaths in the open South Atlantic.
BOX = (-31.0, -41.0, -30.0, -40.0)


def _load():
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("archive_gap", ROOT / "scripts" / "archive_gap.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _swath(west, east, day, track, platform="sentinel-1a"):
    ring = [[west, -41.0], [east, -41.0], [east, -40.0], [west, -40.0], [west, -41.0]]
    return {"day": day, "track": track, "platform": platform, "geometry": {"type": "Polygon", "coordinates": [ring]}}


def test_pass_counts_counts_distinct_day_and_track():
    gap = _load()
    items = [
        _swath(-31.0, -30.5, "2021-01-01", 1),
        _swath(-31.0, -30.5, "2021-01-01", 1),  # second frame of the same pass
        _swath(-31.0, -30.5, "2021-01-13", 1),
    ]
    centres, counts = gap.pass_counts(items, BOX, 0.5)
    assert len(centres) == 4
    west_cells = [c for (x, _), c in zip(centres, counts) if x < -30.5]
    east_cells = [c for (x, _), c in zip(centres, counts) if x > -30.5]
    assert west_cells == [2, 2]
    assert max(east_cells) <= 2  # touching edge may count
    summary = gap.summarise([0, 0, 2, 2], min_passes=1)
    assert summary == {"cells": 4, "median_passes": 1.0, "share_with_none": 0.5, "share_under_1": 0.5}


def test_place_counts_and_count_report(tmp_path, capsys):
    gap = _load()
    folder = tmp_path / "local"
    folder.mkdir()
    (folder / "sentinel-1-grd_2022_h1.json").write_text(json.dumps([_swath(-31.0, -30.6, "2022-02-01", 7)]))
    assert gap.place_counts(json.loads((folder / "sentinel-1-grd_2022_h1.json").read_text()),
                            {"west": (-30.9, -40.5), "east": (-30.1, -40.5)}) == {"west": 1, "east": 0}
    assert gap.main(["count", "--box=" + ",".join(map(str, BOX)), "--years", "2022", "--dir", str(folder),
                     "--cell", "0.5", "--min-passes", "1", "--region", "east=-30.5,-41,-30,-40"]) == 0
    report = json.loads(capsys.readouterr().out)
    year = report["by_year"]["2022"]
    assert year["frames"] == 1 and year["platforms"] == ["sentinel-1a"]
    assert year["east"]["share_with_none"] == 1.0


def test_footprints_must_stay_local(tmp_path):
    gap = _load()
    with pytest.raises(SystemExit):
        gap.main(["count", "--box", "0,0,1,1", "--years", "2022", "--dir", str(tmp_path)])


def test_a_half_year_cut_short_is_fetched_again_and_an_error_body_is_not_zero(tmp_path):
    gap = _load()
    folder = tmp_path / "local"
    calls = []

    def transport(url, body):
        calls.append(json.loads(body)["datetime"])
        return json.dumps({"features": [], "links": []}).encode()

    box = "--box=" + ",".join(map(str, BOX))
    assert gap.main(["fetch", box, "--years", "2022", "--through", "2022-03-31", "--out", str(folder)],
                    transport=transport) == 0
    assert len(calls) == 1 and calls[0].endswith("2022-03-31T23:59:59Z")
    # the full year now: the first half is fetched again to 30 June, the second half once
    assert gap.main(["fetch", box, "--years", "2022", "--out", str(folder)], transport=transport) == 0
    assert len(calls) == 3 and calls[1].endswith("2022-06-30T23:59:59Z")
    # and nothing more the next time
    assert gap.main(["fetch", box, "--years", "2022", "--out", str(folder)], transport=transport) == 0
    assert len(calls) == 3
    with pytest.raises(RuntimeError):
        gap.fetch_footprints(BOX, gap.date(2023, 1, 1), gap.date(2023, 6, 30),
                             transport=lambda url, body: json.dumps({"code": "error"}).encode())
