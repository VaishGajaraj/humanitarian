import csv
import importlib.util
import json
import math
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("build_aois", ROOT / "scripts" / "build_aois.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _report(rows: int) -> str:
    # Made-up rows off the coast of West Africa (open ocean), in the layout of the report's table.
    lines = ["      NAME       LATITUDE    LONGITUDE     WITHIN      POL", ""]
    for n in range(rows):
        life = ("No", "Yes", "Reduced")[n % 3]
        lines += [f"Place {n}    {2 + n / 100:.7f}     {1 + n / 100:.8f}      {n % 2}      1      {life}    9.0", ""]
    return "\n".join(lines)


def test_reads_every_row_and_writes_discs_only_under_local(tmp_path):
    module = _load()
    local = tmp_path / "local"
    local.mkdir()
    (local / "report.txt").write_text(_report(41), encoding="utf-8")
    (local / "points.csv").write_text("event_id,lat,lon,thermal\nyk24-01,2.5,1.5,0\n", encoding="utf-8")
    args = ["--report-text", str(local / "report.txt"), "--points", str(local / "points.csv")]
    with pytest.raises(SystemExit):
        module.main([*args, "--out", str(tmp_path / "elsewhere")])
    assert module.main([*args, "--out", str(local)]) == 0
    shapes = {f["properties"]["event_id"]: f["geometry"] for f in json.loads((local / "aois.geojson").read_text())["features"]}
    assert len(shapes) == 41 * 3 + 3  # the villages, two control years; one hand-copied point with its two
    assert shapes["yhrl24-07"] == shapes["pl21-07"] == shapes["pl20-07"]
    ring = shapes["yk24-01"]["coordinates"][0]
    lon, lat = 1.5, 2.5
    for x, y in ring:
        metres = math.hypot((x - lon) * 111_320 * math.cos(math.radians(lat)), (y - lat) * 110_570)
        assert metres == pytest.approx(200, abs=0.01)
    with (local / "source_thermal.csv").open(newline="") as handle:
        thermal = {r["event_id"]: r["thermal"] for r in csv.DictReader(handle)}
    assert thermal["yhrl24-01"] == "0" and thermal["yhrl24-02"] == "1" and thermal["yk24-01"] == "0"


def test_stops_when_the_report_does_not_give_41_rows(tmp_path):
    local = tmp_path / "local"
    local.mkdir()
    (local / "report.txt").write_text(_report(40), encoding="utf-8")
    with pytest.raises(SystemExit):
        _load().main(["--report-text", str(local / "report.txt"), "--out", str(local)])
    assert not (local / "aois.geojson").exists()
