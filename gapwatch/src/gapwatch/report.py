"""The report: a JSON record with provenance on every number, and a Markdown page."""

from __future__ import annotations

import json
from pathlib import Path

# The report is public. It may name countries and give aggregate counts, never shapes.
FORBIDDEN_KEYS = {"geometry", "coordinates", "bbox", "lat", "lon", "latitude", "longitude", "cells_geojson"}


def assert_no_shapes(value, path: str = "report") -> None:
    if isinstance(value, dict):
        for key, inner in value.items():
            if str(key).lower() in FORBIDDEN_KEYS:
                raise ValueError(f"{path}.{key} would put a shape or coordinate in the report")
            assert_no_shapes(inner, f"{path}.{key}")
    elif isinstance(value, list):
        for index, inner in enumerate(value):
            assert_no_shapes(inner, f"{path}[{index}]")


def changes(current: list[dict], previous: dict | None) -> dict:
    """Flags that appeared or cleared since the previous report, per area."""

    if previous is None:
        return {"previous_run": None, "new": {}, "cleared": {}}
    before = {row["iso3"]: {f["code"] for f in row["flags"]} for row in previous["areas"]}
    new, cleared = {}, {}
    for row in current:
        now = {f["code"] for f in row["flags"]}
        was = before.get(row["iso3"], set())
        if now - was:
            new[row["iso3"]] = sorted(now - was)
        if was - now:
            cleared[row["iso3"]] = sorted(was - now)
    return {"previous_run": previous["run"]["window_end"], "new": new, "cleared": cleared}


def _pct(value) -> str:
    return "n/a" if value is None else f"{round(value * 100)}%"


def to_markdown(report: dict) -> str:
    run = report["run"]
    lines = [
        "# Gaps in free satellite monitoring of crisis areas",
        "",
        f"Window: {run['window_start']} to {run['window_end']} ({run['days']} days), compared with the same weeks in {', '.join(map(str, run['baseline_years'])) or 'no earlier year'}. "
        f"Run {run['ran_at']}. A look is one radar pass, or one day with a scene under {run['max_cloud']:g}% cloud. Minimum: {run['minimum']} looks.",
        "",
        "Labels: the counts are **confirmed** for the catalogue named in each row's provenance; anything said about why a gap exists is not part of this report.",
        "",
    ]
    ch = report["changes"]
    if ch.get("previous_run"):
        lines.append(f"Changes since the run of {ch['previous_run']}:")
        if not ch["new"] and not ch["cleared"]:
            lines.append("- none")
        for code, flags in ch["new"].items():
            lines.append(f"- **{code}** new: {', '.join(flags)}")
        for code, flags in ch["cleared"].items():
            lines.append(f"- {code} cleared: {', '.join(flags)}")
        lines.append("")
    lines += [
        "| Rank | Area | Stake | Priority | Radar: below minimum | Optical: below minimum | No free view | Flags |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for rank, row in enumerate(report["areas"], 1):
        cur = row["current"]
        lines.append(
            f"| {rank} | {row['name']} ({row['iso3']}) | {row['stake']:g} ({row['stake_label']}) | {row['priority']:g} | "
            f"{_pct((cur.get('radar') or {}).get('share_below_minimum'))} | {_pct((cur.get('optical') or {}).get('share_below_minimum'))} | "
            f"{_pct(row['no_free_view_share'])} | {', '.join(f['code'] for f in row['flags']) or 'none'} |"
        )
    flagged = [row for row in report["areas"] if row["flags"]]
    if flagged:
        lines += ["", "## Flagged areas", ""]
    for row in flagged:
        lines.append(f"### {row['name']}")
        lines.append("")
        for flag in row["flags"]:
            lines.append(f"- **{flag['code']}**: {flag['reason']}.")
        if row["alternatives"]:
            lines.append("")
            lines.append("What may still be used (check each before relying on it):")
            for alt in row["alternatives"]:
                lines.append(f"- {alt}")
        lines.append("")
        lines.append(f"Stake: {row['stake_source']}. Provenance: " + "; ".join(
            f"{p['source']} {p['window']}: {p['items']} catalogue items" for p in row["provenance"]))
        lines.append("")
    lines += ["", "Method, limits and how to rerun: `gapwatch/README.md`.", ""]
    return "\n".join(lines)


def write(report: dict, folder: Path) -> tuple[Path, Path]:
    assert_no_shapes(report)
    folder.mkdir(parents=True, exist_ok=True)
    stem = f"gapwatch_{report['run']['window_end']}"
    json_path, md_path = folder / f"{stem}.json", folder / f"{stem}.md"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    md_path.write_text(to_markdown(report), encoding="utf-8")
    return json_path, md_path


def latest_previous(history: Path, before: str) -> dict | None:
    runs = sorted(p for p in history.glob("gapwatch_*.json") if p.stem.split("_", 1)[1] < before)
    return json.loads(runs[-1].read_text(encoding="utf-8")) if runs else None
