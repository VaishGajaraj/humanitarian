"""Voices that read a script aloud.

KokoroVoice runs the open Kokoro-82M model (Apache-2.0) on the CPU through
kokoro-onnx: no account, no cost per minute. SilentVoice makes silence of a length set
by the word count, so tests and machines without the model can still render a reel.
Both return mono float32 samples and a sample rate.
"""

from __future__ import annotations

import hashlib
import os
import re
import urllib.request
from pathlib import Path

import numpy as np

KOKORO_REPO = "https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main"
KOKORO_FILES = {
    "onnx/model.onnx": "8fbea51ea711f2af382e88c833d9e288c6dc82ce5e98421ea61c058ce21a34cb",
}
KOKORO_VOICES = ("am_michael", "af_heart", "bm_george", "am_adam")
DEFAULT_DIR = Path(os.environ.get("STUDIO_KOKORO_DIR", Path.home() / ".cache" / "studio" / "kokoro"))

# How to say what the model would misread. Applied to the spoken text only.
SAY = {
    r"\bSentinel-1([ABC])\b": r"Sentinel one \1",
    r"\bSentinel-1\b": "Sentinel one",
    r"\bSentinel-2\b": "Sentinel two",
    r"\bUCDP\b": "U C D P",
    r"\bESA\b": "E S A",
    r"\bASF\b": "A S F",
    r"\bNASA's\b": "Nasa's",
    r"\bVIIRS\b": "veers",
    r"\bMODIS\b": "moe-dis",
    r"\bEASA\b": "E A S A",
    r"\bkm2\b": "square kilometres",
    r"\bkm\b": "kilometres",
    r"(\d)\s?%": r"\1 percent",
    r"(\d),(\d{3})": r"\1\2",
}


def speakable(text: str) -> str:
    text = re.sub(r"\s*\(([^()]*)\)", r", \1,", text)
    for pattern, replacement in SAY.items():
        text = re.sub(pattern, replacement, text)
    text = re.sub(r"\s*,\s*([.,])", r"\1", text).strip()
    return re.sub(r"\s*,$", "", text)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fetch_kokoro(directory: Path = DEFAULT_DIR, voices: tuple[str, ...] = KOKORO_VOICES) -> Path:
    """Download the model and voices once, check the model against its pinned hash,
    and pack the voices into voices.npz for kokoro-onnx."""
    directory.mkdir(parents=True, exist_ok=True)
    wanted = dict(KOKORO_FILES)
    wanted.update({f"voices/{v}.bin": "" for v in voices})
    for name, expected in wanted.items():
        target = directory / name
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(f"{KOKORO_REPO}/{name}", target)
        if expected and sha256(target) != expected:
            target.unlink()
            raise RuntimeError(f"{name} did not match its pinned hash; removed it")
    packed = {v: np.fromfile(directory / "voices" / f"{v}.bin", dtype=np.float32).reshape(-1, 1, 256)
              for v in voices}
    np.savez(directory / "voices.npz", **packed)
    return directory


class KokoroVoice:
    name = "kokoro"

    def __init__(self, directory: Path = DEFAULT_DIR, voice: str = "am_michael", speed: float = 1.0):
        from kokoro_onnx import Kokoro  # optional dependency: pip install studio[voice]

        if not (directory / "voices.npz").exists():
            raise FileNotFoundError(f"no Kokoro model in {directory}; run `studio fetch-voice`")
        self.model = Kokoro(str(directory / "onnx" / "model.onnx"), str(directory / "voices.npz"))
        self.voice = voice
        self.speed = speed

    def say(self, text: str) -> tuple[np.ndarray, int]:
        samples, rate = self.model.create(speakable(text), voice=self.voice, speed=self.speed,
                                          lang="en-us")
        return np.asarray(samples, dtype=np.float32), rate


class SilentVoice:
    """Silence, about as long as the text would take to read at 150 words a minute."""

    name = "silent"
    rate = 24000

    def say(self, text: str) -> tuple[np.ndarray, int]:
        seconds = max(1.5, len(text.split()) / 2.5)
        return np.zeros(int(seconds * self.rate), dtype=np.float32), self.rate


def get(name: str, directory: Path = DEFAULT_DIR, voice: str = "am_michael"):
    if name == "silent":
        return SilentVoice()
    if name == "kokoro":
        return KokoroVoice(directory, voice)
    raise ValueError(f"unknown voice {name!r}")
