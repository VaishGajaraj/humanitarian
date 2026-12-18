"""Read the text in photos (signs, street plates, shop fronts) with an open model.

Any study that has photos can use it: geolocation looks the names up on a map, other
work could count languages on signs or check a claimed place against the shop names
seen. The default model is Florence-2 base (MIT licence), run on the CPU with its
`<OCR_WITH_REGION>` task, which returns one line per text region.

torch, transformers and pillow are imported only when a reader is made, so the line
handling below can be used and tested without them:

    pip install -e "./common[vision]"
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from pathlib import Path

DEFAULT_MODEL = "florence-community/Florence-2-base"
TASK = "<OCR_WITH_REGION>"

_SPACE = re.compile(r"\s+")
_TAG = re.compile(r"</?s>|<pad>|<loc_\d+>")


def clean_line(text: str) -> str:
    """One text region as plain words: model tokens removed, spaces collapsed."""
    return _SPACE.sub(" ", _TAG.sub(" ", text)).strip()


def lines_from_parsed(parsed: dict, task: str = TASK) -> list[str]:
    """The text lines in a Florence-2 `post_process_generation` result, empty ones dropped.

    The OCR-with-region task gives {"<OCR_WITH_REGION>": {"quad_boxes": [...],
    "labels": [...]}}; the plain OCR task gives {"<OCR>": "text"}. Both are handled.
    """
    value = parsed.get(task, parsed)
    if isinstance(value, str):
        raw = [value]
    elif isinstance(value, dict):
        raw = value.get("labels") or []
    else:
        raw = list(value or [])
    out = []
    for r in raw:
        line = clean_line(str(r))
        if line:
            out.append(line)
    return out


class TextReader:
    """Florence-2 text reader. Greedy decoding, so a rerun gives the same lines."""

    def __init__(self, model_id: str = DEFAULT_MODEL, device: str = "cpu", max_new_tokens: int = 256):
        import torch
        from transformers import AutoProcessor, Florence2ForConditionalGeneration

        self._torch = torch
        self.model_id = model_id
        self.device = device
        self.max_new_tokens = max_new_tokens
        self.processor = AutoProcessor.from_pretrained(model_id)
        self.model = Florence2ForConditionalGeneration.from_pretrained(model_id).to(device).eval()

    def read(self, path: str | Path, task: str = TASK) -> list[str]:
        """Text lines in one image file."""
        from PIL import Image

        image = Image.open(path).convert("RGB")
        inputs = self.processor(text=task, images=image, return_tensors="pt").to(self.device)
        with self._torch.no_grad():
            ids = self.model.generate(
                **inputs, max_new_tokens=self.max_new_tokens, num_beams=1, do_sample=False
            )
        raw = self.processor.batch_decode(ids, skip_special_tokens=False)[0]
        parsed = self.processor.post_process_generation(raw, task=task, image_size=image.size)
        return lines_from_parsed(parsed, task)

    def read_all(self, paths: Iterable[str | Path], task: str = TASK) -> list[list[str]]:
        return [self.read(p, task) for p in paths]
