"""An in-memory typed graph that checks every write, saved as sorted JSON lines.

Objects are keyed by (type, key). Links are (name, source key, target key) with the
endpoint types fixed by the link type. Writes are checked as they happen; link counts
(cardinality) are checked by ``validate`` once a whole action has run, because a new
object and its required links arrive together.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .schema import LINKS, SchemaError, check_object


def digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:16]


class Links(set):
    """The set of links, with both ends indexed so ``out`` and ``into`` need no scan.

    Links are only ever added (no action removes one), so ``add`` is the one write.
    """

    def __init__(self, links=()) -> None:
        super().__init__()
        self.forward: dict[tuple[str, str], set[str]] = {}
        self.back: dict[tuple[str, str], set[str]] = {}
        for link in links:
            self.add(link)

    def add(self, link: tuple[str, str, str]) -> None:
        if link in self:
            return
        super().add(link)
        name, source, target = link
        self.forward.setdefault((name, source), set()).add(target)
        self.back.setdefault((name, target), set()).add(source)

    def _refuse(self, *_args, **_kwargs):
        raise TypeError("links are only ever added, one at a time, with add()")

    update = remove = discard = pop = clear = _refuse
    __ior__ = __iand__ = __isub__ = __ixor__ = _refuse
    difference_update = intersection_update = symmetric_difference_update = _refuse


class Graph:
    def __init__(self) -> None:
        self.objects: dict[tuple[str, str], dict] = {}
        self.links = Links()

    def copy(self) -> "Graph":
        """An independent copy. Property values are text, numbers or lists of text, so a copy of
        each property table, and of each list in it, shares nothing that can be changed."""
        out = Graph()
        out.objects = {k: {p: list(v) if isinstance(v, list) else v for p, v in props.items()}
                       for k, props in self.objects.items()}
        out.links = Links(self.links)
        return out

    # ------------------------------------------------------------------ writes
    def put(self, otype: str, props: dict) -> str:
        clean = {k: v for k, v in props.items() if v not in (None, "", [])}
        key = check_object(otype, clean)
        self.objects[(otype, key)] = clean
        return key

    def link(self, name: str, source: str, target: str) -> None:
        spec = LINKS.get(name)
        if spec is None:
            raise SchemaError(f"no link type {name!r}")
        if (spec.source, source) not in self.objects:
            raise SchemaError(f"{name}: no {spec.source} {source!r}")
        if (spec.target, target) not in self.objects:
            raise SchemaError(f"{name}: no {spec.target} {target!r}")
        self.links.add((name, source, target))

    # ------------------------------------------------------------------ reads
    def get(self, otype: str, key: str) -> dict | None:
        return self.objects.get((otype, key))

    def all(self, otype: str) -> dict[str, dict]:
        return {k: v for (t, k), v in self.objects.items() if t == otype}

    def out(self, name: str, source: str) -> list[str]:
        return sorted(self.links.forward.get((name, source), ()))

    def into(self, name: str, target: str) -> list[str]:
        return sorted(self.links.back.get((name, target), ()))

    def object_digest(self, otype: str, key: str) -> str | None:
        obj = self.get(otype, key)
        return None if obj is None else digest(obj)

    # ------------------------------------------------------------------ checks
    def validate(self) -> list[str]:
        problems = []
        for spec in LINKS.values():
            for key in self.all(spec.source):
                n = len(self.out(spec.name, key))
                if n < spec.min_out:
                    problems.append(f"{spec.source} {key!r} needs at least {spec.min_out} {spec.name} link(s), has {n}")
                if spec.max_out is not None and n > spec.max_out:
                    problems.append(f"{spec.source} {key!r} may have at most {spec.max_out} {spec.name} link(s), has {n}")
        return problems

    # ------------------------------------------------------------------ files
    def save(self, folder: Path) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        objs = [{"type": t, "key": k, "props": v} for (t, k), v in sorted(self.objects.items())]
        lines = [{"link": n, "from": s, "to": t} for n, s, t in sorted(self.links)]
        (folder / "objects.jsonl").write_text("".join(json.dumps(o, sort_keys=True, ensure_ascii=False) + "\n" for o in objs), encoding="utf-8")
        (folder / "links.jsonl").write_text("".join(json.dumps(o, sort_keys=True) + "\n" for o in lines), encoding="utf-8")

    @classmethod
    def load(cls, folder: Path) -> "Graph":
        g = cls()
        for line in (folder / "objects.jsonl").read_text(encoding="utf-8").splitlines():
            o = json.loads(line)
            g.put(o["type"], o["props"])
        for line in (folder / "links.jsonl").read_text(encoding="utf-8").splitlines():
            o = json.loads(line)
            g.link(o["link"], o["from"], o["to"])
        return g
