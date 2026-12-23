"""The sea ledger counts sea squares only, from a zone list (made-up zones in the open South Atlantic)."""

import csv
import importlib.util
import json
from datetime import date
from pathlib import Path

from conftest import ATLANTIC, FakeCatalogue

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "sea_ledger.py"
spec = importlib.util.spec_from_file_location("sea_ledger", SCRIPT)
sea_ledger = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sea_ledger)


def every_month(year, bounds):
    return [(f"{year}-{m:02d}-10", bounds) for m in range(1, 13)]


def test_land_is_cut_out_and_a_skipped_zone_reads_dark(tmp_path):
    zones = tmp_path / "zones.csv"
    # Zone A is a 2 x 2 degree box holding made-up country AAA (1 x 1); zone B is open sea.
    zones.write_text("# test\nid,name,west,south,east,north,why\n"
                     "Z-A,Alpha sea,-21,-41,-19,-39,test\nZ-B,Beta sea,-31,-41,-30,-40,test\n")
    table = {("sentinel-1-grd", 2021): every_month(2021, (-21, -41, -19, -39))}  # only zone A is imaged
    out = tmp_path / "out"
    code = sea_ledger.main(["--zones", str(zones), "--from-year", "2021", "--to-year", "2021",
                            "--local", str(tmp_path / "local"), "--out", str(out)],
                           transport=FakeCatalogue(table), fetch_boundaries=lambda url: json.dumps(ATLANTIC).encode(),
                           today=date(2022, 1, 5))
    assert code == 0
    rows = {(r["iso3"], r["quarter"]): r for r in csv.DictReader((out / "ledger.csv").open())}
    # 2 x 2 degrees is 64 squares of 0.25; the 1 x 1 land square (16 squares) is cut out.
    assert rows[("Z-A", "1")]["cells"] == "48"
    assert float(rows[("Z-A", "1")]["share_below_minimum"]) == 0.0
    assert float(rows[("Z-B", "1")]["share_below_minimum"]) == 1.0


def test_an_empty_box_is_refused(tmp_path):
    zones = tmp_path / "zones.csv"
    zones.write_text("id,name,west,south,east,north,why\nZ-X,Bad,5,5,5,6,test\n")
    try:
        sea_ledger.load_zones(zones)
    except ValueError as error:
        assert "Z-X" in str(error)
    else:
        raise AssertionError("an empty box was accepted")


def test_passes_count_only_scenes_over_the_sea(tmp_path):
    zones = tmp_path / "zones.csv"
    # A scene over the land square only (inside zone A's box) must not count as a pass at sea.
    zones.write_text("id,name,west,south,east,north,why\nZ-A,Alpha sea,-21,-41,-19,-39,test\n")
    table = {("sentinel-1-grd", 2021): every_month(2021, (-19.9, -39.9, -19.1, -39.1))}
    out = tmp_path / "out"
    sea_ledger.main(["--zones", str(zones), "--from-year", "2021", "--to-year", "2021",
                     "--local", str(tmp_path / "local"), "--out", str(out)],
                    transport=FakeCatalogue(table), fetch_boundaries=lambda url: json.dumps(ATLANTIC).encode(),
                    today=date(2022, 1, 5))
    rows = list(csv.DictReader((out / "ledger.csv").open()))
    assert all(r["passes"] == "0" for r in rows)


def test_a_redrawn_zone_is_counted_again_not_reused(tmp_path):
    zones, out = tmp_path / "zones.csv", tmp_path / "out"
    table = {("sentinel-1-grd", 2021): every_month(2021, (-21, -41, -19, -39))}

    def run(box_):
        zones.write_text(f"id,name,west,south,east,north,why\nZ-A,Alpha sea,{box_},test\n")
        sea_ledger.main(["--zones", str(zones), "--from-year", "2021", "--to-year", "2021",
                         "--local", str(tmp_path / "local"), "--out", str(out)],
                        transport=FakeCatalogue(table), fetch_boundaries=lambda url: json.dumps(ATLANTIC).encode(),
                        today=date(2022, 1, 5))
        return next(csv.DictReader((out / "ledger.csv").open()))

    assert float(run("-21,-41,-19,-39")["share_below_minimum"]) == 0.0
    # Same id, new box where nothing was imaged: the old answer must not come back.
    assert float(run("-31,-41,-30,-40")["share_below_minimum"]) == 1.0
