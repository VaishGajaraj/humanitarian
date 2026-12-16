"""Turning coverage counts into flags, a priority order and what is left to use."""

from __future__ import annotations

import statistics
from dataclasses import dataclass

DARK_SHARE = 0.25  # a flag needs at least this share of the area below the minimum
DROP_RATIO = 0.5  # a drop flag needs the median to fall to half the baseline or less


@dataclass(frozen=True)
class Flag:
    code: str
    reason: str


def minimum_looks(days: int) -> int:
    """About one look a month: 3 in a 90-day window, never fewer than 1."""

    return max(1, round(days / 30))


def joint_blind_share(radar_counts: list[int], optical_counts: list[int], minimum: int) -> float | None:
    if not radar_counts or len(radar_counts) != len(optical_counts):
        return None
    blind = sum(r < minimum and o < minimum for r, o in zip(radar_counts, optical_counts))
    return round(blind / len(radar_counts), 3)


def flags_for(current: dict, baselines: dict, *, joint_blind: float | None) -> list[Flag]:
    """``current`` and ``baselines`` map a source kind ("radar", "optical") to summaries;
    ``baselines`` holds a list of summaries per kind, one per earlier window."""

    flags: list[Flag] = []
    for kind, label in (("radar", "free radar"), ("optical", "cloud-free free optical")):
        now = current.get(kind)
        if not now or not now.get("cells"):
            continue
        share = now["share_below_minimum"]
        if share >= DARK_SHARE:
            flags.append(Flag(f"{kind.upper()}_DARK",
                              f"{round(share * 100)}% of the area had fewer than {now['minimum']} {label} looks"))
        earlier = [b["median"] for b in baselines.get(kind, []) if b.get("cells")]
        if earlier:
            base = statistics.median(earlier)
            if base >= now["minimum"] and now["median"] <= DROP_RATIO * base:
                flags.append(Flag(f"{kind.upper()}_DROP",
                                  f"median {label} looks fell from {base:g} to {now['median']:g} against the same weeks in earlier years"))
    if joint_blind is not None and joint_blind >= DARK_SHARE:
        flags.append(Flag("NO_FREE_VIEW",
                          f"{round(joint_blind * 100)}% of the area had too few looks from both free radar and cloud-free optical"))
    return flags


def priority(stake: float, current: dict, joint_blind: float | None) -> float:
    """Stake times the worst share of the area left without a usable free view.
    Areas blind on both radar and optical count fully; radar-only gaps count a quarter,
    because cloud-free optical still sees there in this window."""

    radar = (current.get("radar") or {}).get("share_below_minimum") or 0.0
    joint = joint_blind or 0.0
    return round(stake * (joint + 0.25 * max(0.0, radar - joint)), 3)


ALTERNATIVES = {
    "RADAR_ONLY": [
        "Cloud-free optical (Sentinel-2, Landsat) still sees this area in this window; radar matters most under cloud, smoke or at night.",
    ],
    "RADAR": [
        "NISAR (L-band radar, free since 2026): check NASA's ASF catalogue for passes; needs a free Earthdata login.",
        "Ask whether a Copernicus Emergency Management Service activation can add Sentinel-1 acquisitions; requests come through authorised users such as UN agencies or national civil protection.",
    ],
    "NO_FREE_VIEW": [
        "Copernicus EMS rapid mapping and UNOSAT can task commercial satellites for authorised users (UN agencies, civil protection, some NGOs through them).",
        "The International Charter Space and Major Disasters covers natural and technological disasters, not armed conflict as such; floods or droughts inside a conflict area can still qualify.",
        "Commercial providers' humanitarian or open-data programmes (for example Maxar's Open Data Program for sudden disasters, Capella and ICEYE open data) cover some events; check each one.",
        "Night lights (VIIRS) and fire detections (FIRMS) are free and daily, but coarse.",
    ],
}


def alternatives_for(flags: list[Flag]) -> list[str]:
    codes = {flag.code for flag in flags}
    out: list[str] = []
    if codes & {"RADAR_DARK", "RADAR_DROP"}:
        if "NO_FREE_VIEW" not in codes and not codes & {"OPTICAL_DARK", "OPTICAL_DROP"}:
            out += ALTERNATIVES["RADAR_ONLY"]
        out += ALTERNATIVES["RADAR"]
    if "NO_FREE_VIEW" in codes or codes & {"OPTICAL_DARK", "OPTICAL_DROP"}:
        out += ALTERNATIVES["NO_FREE_VIEW"]
    return out


def sort_key(row: dict) -> tuple:
    """Order report rows: highest priority first, then any flagged country above
    quiet ones (cloud-only flags have priority 0), then by stake, then code."""
    return (-row["priority"], 0 if row["flags"] else 1, -row["stake"], row["iso3"])
