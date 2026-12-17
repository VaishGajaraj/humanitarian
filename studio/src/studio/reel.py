"""Render a script into a vertical reel: cards, voice, captions and a manifest.

ffmpeg does the joining (H.264 + AAC, 30 frames a second, 1080 x 1920), so the only
programs needed are Python and ffmpeg. The reel is a draft file; nothing here uploads it.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from . import frames
from .script import Script

PAD = 0.45  # seconds of quiet after each card's line
COUNT_STEP = 1 / 15  # seconds per count-up frame


@dataclass
class Rendered:
    video: Path | None
    captions: Path
    manifest: Path
    durations: list[float]


def _srt_time(seconds: float) -> str:
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3_600_000)
    minutes, millis = divmod(millis, 60_000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def captions(lines: list[str], durations: list[float]) -> str:
    out, start = [], 0.0
    for index, (line, length) in enumerate(zip(lines, durations), start=1):
        out += [str(index), f"{_srt_time(start)} --> {_srt_time(start + length - 0.1)}", line, ""]
        start += length
    return "\n".join(out)


def _write_wav(path: Path, samples: np.ndarray, rate: int) -> None:
    clipped = np.clip(samples, -1, 1)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes((clipped * 32767).astype("<i2").tobytes())


def cards(script: Script) -> list[frames.Card]:
    total = len(script.beats) + 2
    kicker = f"Finding {script.finding.key} · open satellite data"
    out = [frames.Card(kicker=kicker, body=script.title, label=script.label, progress=1 / total)]
    for index, beat in enumerate(script.beats, start=2):
        out.append(frames.Card(kicker=kicker, body=beat.text, label=beat.label, hero=beat.hero,
                               progress=index / total))
    out.append(frames.Card(kicker="Status", body=script.closing, label=script.label,
                           hero=None, progress=1.0))
    return out


def render(script: Script, voice, out: Path, video: bool = True, ffmpeg: str | None = None) -> Rendered:
    out.mkdir(parents=True, exist_ok=True)
    ffmpeg = ffmpeg or shutil.which("ffmpeg")
    lines = script.spoken()
    clips, rate = [], None
    for line in lines:
        samples, rate = voice.say(line)
        clips.append(np.concatenate([samples, np.zeros(int(PAD * rate), dtype=np.float32)]))
    durations = [len(c) / rate for c in clips]

    caption_path = out / "captions.srt"
    caption_path.write_text(captions(lines, durations), encoding="utf-8")

    video_path = None
    if video:
        if not ffmpeg:
            raise RuntimeError("ffmpeg not found; install it or pass video=False")
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            listing = []
            for index, (card, length) in enumerate(zip(cards(script), durations)):
                paths = frames.frames(card, tmp, f"card{index:02d}")
                for path in paths[:-1]:
                    listing.append((path, COUNT_STEP))
                listing.append((paths[-1], max(0.5, length - COUNT_STEP * (len(paths) - 1))))
            concat = tmp / "cards.txt"
            body = [f"file '{p}'\nduration {d:.3f}" for p, d in listing]
            body.append(f"file '{listing[-1][0]}'")  # the concat demuxer needs the last file twice
            concat.write_text("\n".join(body) + "\n")
            audio = tmp / "voice.wav"
            _write_wav(audio, np.concatenate(clips), rate)
            video_path = out / "reel.mp4"
            subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                            "-i", str(concat), "-i", str(audio), "-vf", "fps=30,format=yuv420p",
                            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-tune",
                            "stillimage", "-c:a", "aac", "-b:a", "128k", "-shortest",
                            "-movflags", "+faststart", str(video_path)], check=True)

    manifest = out / "manifest.json"
    manifest.write_text(json.dumps({
        "finding": script.finding.ref,
        "finding_digest": script.finding.digest,
        "commit": script.commit,
        "label": script.label,
        "voice": getattr(voice, "name", type(voice).__name__),
        "seconds": round(sum(durations), 2),
        "cards": [{"text": line, "seconds": round(d, 2)} for line, d in zip(lines, durations)],
        "video": video_path.name if video_path else None,
        "published": False,
    }, indent=2) + "\n", encoding="utf-8")
    return Rendered(video_path, caption_path, manifest, durations)
