import importlib.util
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from sudan_radar.pc_rtc import RtcScene

ROOT = Path(__file__).resolve().parents[1]
HEADER = "event_id,kind,source_org,source_url,state,locality,window_start,window_end,label\n"
SQUARE = {"type": "Polygon", "coordinates": [[[-30.0, -40.0], [-29.99, -40.0], [-29.99, -39.99], [-30.0, -39.99], [-30.0, -40.0]]]}


def test_counts_passes_per_year_and_merges_frames(tmp_path, monkeypatch, capsys):
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location("pc_site_coverage", ROOT / "scripts" / "pc_site_coverage.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    def fake_search(box, start, end):
        if start.year == 2021:
            days = [(1, 5), (1, 5), (2, 6), (3, 7), (4, 8), (5, 9), (6, 10), (7, 11)]  # 7 days, one doubled
        else:
            days = [(3, 1)]
        return [
            RtcScene(f"s{i}", datetime(start.year, m, d, 4, tzinfo=timezone.utc), "DESCENDING", 138, None, None, ())
            for i, (m, d) in enumerate(days)
        ]

    monkeypatch.setattr(module, "search_rtc", fake_search)
    events = tmp_path / "table.csv"
    events.write_text(
        HEADER + "e1,burned,Example Monitor,https://example.org/r,Example State,Example Locality,2022-06-01,2022-06-10,confirmed\n",
        encoding="utf-8",
    )
    local = tmp_path / "local"
    local.mkdir()
    aois = local / "aois.geojson"
    aois.write_text(json.dumps({"features": [{"properties": {"event_id": "e1"}, "geometry": SQUARE}]}), encoding="utf-8")

    assert module.main(["--events", str(events), "--aois", str(aois), "--years", "2021-2022", "--through", str(date(2022, 6, 1))]) == 0
    report = json.loads(capsys.readouterr().out)["table"]
    assert report["sites"] == 1
    assert report["by_year"]["2021"] == {"median_passes": 7, "sites_under_6": 0}
    assert report["by_year"]["2022"] == {"median_passes": 1, "sites_under_6": 1}
