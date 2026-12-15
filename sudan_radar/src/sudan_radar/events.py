"""Ground-truth events: burnings that established monitors have already published.

The public table names the source and the area at state or locality level only.
Each event's precise area of interest is kept in ``local/aois.geojson``, which is
git-ignored and never committed. That way the validation can run on exact
footprints while nothing in the repository can point anyone to a village.
"""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass
from datetime import date
from enum import Enum
from pathlib import Path

from .guardrails import ClaimLabel, assert_public_safe

RAINY_MONTHS = frozenset({6, 7, 8, 9})  # June to September across most of Sudan


class EventKind(str, Enum):
    BURNED = "burned"  # a settlement a monitor reported as burned or razed
    CONTROL = "control"  # a settlement with no reported damage in the window


@dataclass(frozen=True)
class GroundTruthEvent:
    event_id: str
    kind: EventKind
    source_org: str
    source_url: str
    state: str
    locality: str
    window_start: date  # last date the settlement is reported intact
    window_end: date  # first date the damage is reported
    label: ClaimLabel  # how sure the source is about the damage

    def __post_init__(self) -> None:
        if self.window_end < self.window_start:
            raise ValueError(f"{self.event_id}: window ends before it starts")
        if not self.source_url.startswith("https://"):
            raise ValueError(f"{self.event_id}: source_url must be an https link")
        assert_public_safe(self.to_public_dict(), path=self.event_id)

    @property
    def rainy_season(self) -> bool:
        """True if any part of the damage window falls in June to September."""

        month = self.window_start.month
        current = date(self.window_start.year, month, 1)
        while current <= self.window_end:
            if current.month in RAINY_MONTHS:
                return True
            year, month = (current.year + 1, 1) if current.month == 12 else (current.year, current.month + 1)
            current = date(year, month, 1)
        return False

    def to_public_dict(self) -> dict[str, str]:
        data = asdict(self)
        return {
            key: (value.value if isinstance(value, Enum) else value.isoformat() if isinstance(value, date) else value)
            for key, value in data.items()
        }


PUBLIC_COLUMNS = (
    "event_id",
    "kind",
    "source_org",
    "source_url",
    "state",
    "locality",
    "window_start",
    "window_end",
    "label",
)


def load_events(path: Path) -> list[GroundTruthEvent]:
    """Read the public event table. Rejects any column outside the public schema."""

    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        extra = set(reader.fieldnames or ()) - set(PUBLIC_COLUMNS)
        if extra:
            raise ValueError(f"{path.name}: columns not allowed in the public table: {sorted(extra)}")
        events = [
            GroundTruthEvent(
                event_id=row["event_id"].strip(),
                kind=EventKind(row["kind"].strip().lower()),
                source_org=row["source_org"].strip(),
                source_url=row["source_url"].strip(),
                state=row["state"].strip(),
                locality=row["locality"].strip(),
                window_start=date.fromisoformat(row["window_start"].strip()),
                window_end=date.fromisoformat(row["window_end"].strip()),
                label=ClaimLabel.parse(row["label"]),
            )
            for row in reader
        ]
    ids = [event.event_id for event in events]
    duplicates = {event_id for event_id in ids if ids.count(event_id) > 1}
    if duplicates:
        raise ValueError(f"{path.name}: duplicate event ids: {sorted(duplicates)}")
    return events


def load_local_aois(path: Path) -> dict[str, dict]:
    """Read private footprints keyed by event_id from a GeoJSON FeatureCollection.

    This file must stay in ``local/``. The function refuses to read it from
    anywhere else so it cannot be committed by accident through a wrong path.
    """

    if "local" not in path.resolve().parts:
        raise PermissionError("areas of interest must be stored under a local/ folder")
    collection = json.loads(path.read_text(encoding="utf-8"))
    aois: dict[str, dict] = {}
    for feature in collection.get("features", []):
        event_id = feature.get("properties", {}).get("event_id")
        if not event_id:
            raise ValueError("every local AOI feature needs properties.event_id")
        aois[event_id] = feature["geometry"]
    return aois
