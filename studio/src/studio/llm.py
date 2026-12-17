"""Optional: let a language model rewrite a script's lines in a plainer, spoken voice.

Off by default; the template in script.py needs no model and no key. When it runs, every
rewritten line must pass ground.problems against the finding (no new numbers, no new
number words, no ruled-out topics); a line that fails keeps its original wording.

Uses the Anthropic API (set ANTHROPIC_API_KEY, or sign in with `ant auth login`). The
model is set by STUDIO_MODEL (default claude-opus-5-5; claude-haiku-5-5 costs far less).
Server-side fallbacks are on, so a refused request is retried on a fallback model.
"""

from __future__ import annotations

import json
import os

from . import ground
from .script import Beat, Script, hero

MODEL = os.environ.get("STUDIO_MODEL", "claude-opus-5-5")
INSTRUCTIONS = """You rewrite lines for a short vertical video about a research finding.
Rules: keep every fact exactly as given; add no number, date, name, place or claim that is
not in the line or the finding; keep each line under 30 words; plain spoken English; no em
dashes; no hype words. Return JSON only: {"lines": ["...", ...]} with one entry per input
line, in order."""


def rewrite(script: Script, client=None, model: str = MODEL) -> tuple[Script, list[str]]:
    """A copy of the script with rewritten beats, and the lines that were rejected."""
    if client is None:
        import anthropic

        client = anthropic.Anthropic()
    lines = [b.text for b in script.beats]
    response = client.beta.messages.create(
        model=model,
        max_tokens=2000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": "low"},
        system=INSTRUCTIONS,
        messages=[{"role": "user", "content": json.dumps(
            {"finding": script.finding.raw, "lines": lines})}],
    )
    if response.stop_reason == "refusal":
        return script, ["the model declined; kept the template wording"]
    text = "".join(block.text for block in response.content if block.type == "text")
    try:
        proposed = json.loads(text[text.index("{"): text.rindex("}") + 1])["lines"]
    except (ValueError, KeyError):
        return script, ["the reply was not the JSON asked for; kept the template wording"]
    beats, rejected = [], []
    for beat, new in zip(script.beats, proposed + lines[len(proposed):]):
        problems = ground.problems(new, script.finding.raw)
        if problems or not new.strip():
            rejected.append(f"{new!r}: {'; '.join(problems) or 'empty'}")
            beats.append(beat)
        else:
            beats.append(Beat(new.strip(), beat.label, hero(new.strip())))
    return Script(script.finding, script.title, beats, script.label, script.commit,
                  script.notes), rejected
