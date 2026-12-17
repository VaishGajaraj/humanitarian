"""Vertical cards (1080 x 1920) for a reel, drawn with matplotlib.

Each beat gets one card: a small kicker, the beat's key figure large, the sentence under
it and the source along the bottom. Text stays inside the middle of the frame, clear of
the strips that Instagram, TikTok and YouTube cover with their own buttons. When the key
figure is a number it counts up over the first frames, the only motion in the reel.
"""

from __future__ import annotations

import re
import textwrap
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

WIDTH, HEIGHT, DPI = 1080, 1920, 100
SAFE_TOP, SAFE_BOTTOM = 260, 420  # pixels left clear for the apps' own buttons
LEFT = 90

INK = "#f2f2ee"
MUTED = "#9a9da4"
PAPER = "#111317"
LABEL_COLOURS = {"confirmed": "#4fb286", "likely": "#e0a43a", "unverified": "#8a8f98"}
ACCENT = "#e86a4a"


@dataclass
class Card:
    kicker: str
    body: str
    label: str
    hero: str | None = None
    footer: str = "github.com/VaishGajaraj/humanitarian"
    progress: float = 0.0  # 0 to 1, drawn as a thin bar at the top of the safe area


def _y(pixels_from_top: float) -> float:
    return 1 - pixels_from_top / HEIGHT


def _x(pixels: float) -> float:
    return pixels / WIDTH


def count_up(hero: str, fraction: float) -> str:
    """The hero figure part of the way to its value, keeping its format ('82%', '1,115')."""
    match = re.fullmatch(r"(\d[\d,]*)(\.\d+)?(%?)", hero)
    if not match or fraction >= 1:
        return hero
    whole, decimals, percent = match.groups()
    value = float((whole + (decimals or "")).replace(",", "")) * max(0.0, fraction)
    places = len(decimals) - 1 if decimals else 0
    text = f"{value:,.{places}f}" if "," in whole else f"{value:.{places}f}"
    return text + percent


def draw(card: Card, path: Path, hero_text: str | None = None) -> Path:
    figure = plt.figure(figsize=(WIDTH / DPI, HEIGHT / DPI), dpi=DPI, facecolor=PAPER)
    axes = figure.add_axes((0, 0, 1, 1))
    axes.set_axis_off()
    axes.set_xlim(0, 1)
    axes.set_ylim(0, 1)

    # progress bar across the top of the safe area
    axes.add_patch(plt.Rectangle((_x(LEFT), _y(SAFE_TOP)), _x(WIDTH - 2 * LEFT), 0.003,
                                 color="#2a2d33", lw=0))
    axes.add_patch(plt.Rectangle((_x(LEFT), _y(SAFE_TOP)), _x(WIDTH - 2 * LEFT) * card.progress,
                                 0.003, color=ACCENT, lw=0))

    axes.text(_x(LEFT), _y(SAFE_TOP + 70), card.kicker.upper(), color=MUTED, fontsize=26,
              fontweight="bold", va="center")

    top = SAFE_TOP + 170
    shown = hero_text if hero_text is not None else card.hero
    if shown:
        size = 150 if len(card.hero or shown) <= 6 else 96
        axes.text(_x(LEFT), _y(top + 110), shown, color=ACCENT, fontsize=size, fontweight="bold",
                  va="center")
        top += 280
    width = 26 if shown else 22
    size = 46 if shown else 54
    lines = textwrap.wrap(card.body, width=width)
    while len(lines) * size * 1.9 > HEIGHT - SAFE_BOTTOM - top - 120 and size > 30:
        size -= 4
        width += 3
        lines = textwrap.wrap(card.body, width=width)
    axes.text(_x(LEFT), _y(top), "\n".join(lines), color=INK, fontsize=size, va="top",
              linespacing=1.35, fontweight="normal" if shown or card.kicker == "Status" else "bold")

    colour = LABEL_COLOURS.get(card.label, MUTED)
    axes.text(_x(LEFT), _y(HEIGHT - SAFE_BOTTOM - 40), f" {card.label.upper()} ", color=PAPER,
              fontsize=24, fontweight="bold", va="center",
              bbox={"boxstyle": "round,pad=0.4", "facecolor": colour, "edgecolor": colour})
    axes.text(_x(LEFT), _y(HEIGHT - SAFE_BOTTOM + 40), card.footer, color=MUTED, fontsize=24,
              va="center")
    figure.savefig(path, dpi=DPI, facecolor=PAPER)
    plt.close(figure)
    return path


def frames(card: Card, directory: Path, stem: str, steps: int = 8) -> list[Path]:
    """The card's frames: a count-up when the hero is a number, then the final card."""
    out = []
    numeric = bool(card.hero and re.fullmatch(r"\d[\d,]*(\.\d+)?%?", card.hero))
    if numeric:
        for step in range(steps):
            out.append(draw(card, directory / f"{stem}-{step:02d}.png",
                            count_up(card.hero, step / steps)))
    out.append(draw(card, directory / f"{stem}-final.png"))
    return out
