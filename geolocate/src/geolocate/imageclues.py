"""Clue kinds and a likely country read from a photo with an open image model.

The model is CLIP (any Hugging Face CLIP checkpoint). Each clue kind in
`geolocate.ALL_KINDS` has one fixed text prompt in `KIND_PROMPTS`. The model scores how
well the photo fits every prompt; a kind counts as seen when its score stands well above
the usual score for that kind on other street photos:

    reader = ClipReader("openai/clip-vit-large-patch14")
    sims = reader.kind_scores(images)          # one row per image, one column per kind
    cal = Calibration.fit(other_sims)          # usual score of each kind, from other photos
    kinds = cal.pick(sims[0], z=1.5, top=3)    # e.g. ["tram", "major_road"]

    reader.rank_places(images, ["Poland", "Belarus", ...])   # most likely first

`Calibration` and `pick` need only numpy, so other projects can reuse them with any
scorer. `ClipReader` needs the optional packages torch, transformers and pillow
(`pip install -e ".[image]"`). Photos of places only: nothing here looks at people.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .features import ALL_KINDS

# One prompt per clue kind, written before any test photo was scored (17 Dec 2026).
KIND_PROMPTS: dict[str, str] = {
    "railway": "a street photo with railway tracks",
    "tram": "a street photo with tram tracks or a tram",
    "major_road": "a photo of a wide multi-lane main road",
    "secondary_road": "a photo of a two-lane town road",
    "water_body": "a photo with a river or a lake",
    "bridge": "a photo of a bridge",
    "power_line": "a photo with overhead power lines and pylons",
    "substation": "a photo of an electrical substation",
    "comm_tower": "a photo of a tall radio or telecom tower",
    "cemetery": "a photo of a cemetery with graves",
    "sports_pitch": "a photo of a sports field or stadium",
    "playground": "a photo of a children's playground",
    "garage_rows": "a photo of a row of lock-up garages",
    "industrial": "a photo of factories and an industrial area",
    "park": "a photo of a city park with trees and paths",
    "fuel_station": "a photo of a petrol station",
    "place_of_worship": "a photo of a church or a mosque",
    "school": "a photo of a school building",
    "hospital": "a photo of a hospital building",
    "pharmacy": "a photo of a pharmacy shop front",
    "supermarket": "a photo of a supermarket",
    "bank": "a photo of a bank branch",
    "hotel": "a photo of a hotel building",
    "shopping_mall": "a photo of a shopping mall",
    "station": "a photo of a train or bus station",
    "monument": "a photo of a monument or memorial",
    "university": "a photo of a university building",
    "post_office": "a photo of a post office",
    "market": "a photo of an outdoor market with stalls",
    "government": "a photo of a government administration building",
    "police_station": "a photo of a police station",
    "museum": "a photo of a museum building",
    "theatre": "a photo of a theatre building",
}
KINDS: list[str] = list(KIND_PROMPTS)
assert set(KINDS) == set(ALL_KINDS), "every clue kind needs exactly one prompt"

PLACE_PROMPT = "A street view photo in {}."


@dataclass(frozen=True)
class Calibration:
    """Usual score of each kind on street photos, so one kind's score can be read against its own spread."""

    mean: np.ndarray
    std: np.ndarray

    @classmethod
    def fit(cls, sims: np.ndarray) -> Calibration:
        sims = np.asarray(sims, dtype=float)
        if sims.ndim != 2 or len(sims) < 2:
            raise ValueError("need a 2-D array with at least two photos")
        return cls(sims.mean(axis=0), np.maximum(sims.std(axis=0), 1e-9))

    def z(self, sims: np.ndarray) -> np.ndarray:
        return (np.asarray(sims, dtype=float) - self.mean) / self.std

    def pick(self, sims: np.ndarray, z: float = 1.5, top: int = 3, kinds: list[str] = KINDS) -> list[str]:
        """Kinds whose score is at least `z` spreads above usual, highest first, at most `top`."""
        zs = self.z(sims)
        order = [i for i in np.argsort(-zs, kind="stable") if zs[i] >= z]
        return [kinds[i] for i in order[:top]]


def _embedding(out):
    """The projected embedding: older transformers return a tensor, newer ones an
    output object whose pooler_output holds it."""
    return out if hasattr(out, "norm") else out.pooler_output


class ClipReader:
    """Scores photos against the clue prompts and against place names with a CLIP model."""

    def __init__(self, model: str = "openai/clip-vit-large-patch14", device: str = "cpu"):
        import torch
        from transformers import CLIPModel, CLIPProcessor

        self._torch = torch
        self.model = CLIPModel.from_pretrained(model).to(device).eval()
        self.proc = CLIPProcessor.from_pretrained(model)
        self.device = device
        self._text_cache: dict[tuple[str, ...], object] = {}

    def _text(self, prompts: list[str]):
        key = tuple(prompts)
        if key not in self._text_cache:
            with self._torch.no_grad():
                t = self.proc(text=list(prompts), return_tensors="pt", padding=True).to(self.device)
                f = _embedding(self.model.get_text_features(**t))
                self._text_cache[key] = f / f.norm(dim=-1, keepdim=True)
        return self._text_cache[key]

    def image_features(self, images: list, batch: int = 16):
        from PIL import Image

        out = []
        for i in range(0, len(images), batch):
            ims = [Image.open(p).convert("RGB") if isinstance(p, (str, Path)) else p for p in images[i : i + batch]]
            with self._torch.no_grad():
                px = self.proc(images=ims, return_tensors="pt").to(self.device)
                f = _embedding(self.model.get_image_features(**px))
            out.append(f / f.norm(dim=-1, keepdim=True))
        return self._torch.cat(out)

    def scores(self, images: list, prompts: list[str], features=None) -> np.ndarray:
        """Cosine similarity of each photo (rows) with each prompt (columns)."""
        f = self.image_features(images) if features is None else features
        return (f @ self._text(prompts).T).cpu().numpy()

    def kind_scores(self, images: list, features=None) -> np.ndarray:
        return self.scores(images, [KIND_PROMPTS[k] for k in KINDS], features)

    def rank_places(self, images: list, places: list[str], features=None) -> list[list[str]]:
        """For each photo, the candidate places ordered from most to least likely."""
        s = self.scores(images, [PLACE_PROMPT.format(p) for p in places], features)
        return [[places[i] for i in np.argsort(-row, kind="stable")] for row in s]
