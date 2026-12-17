"""studio: turn merged findings into draft reels, threads and newsletter sections.

    studio list                         findings the repo holds, with their labels
    studio draft EDITORIAL.md#A --reel  write drafts (and a reel) for one finding
    studio new --since origin/main~1    drafts for every finding added or changed since a commit
    studio fetch-voice                  download the open Kokoro voice model once

Drafts go to posts/drafts/auto/<file>-<key>-<slug>/. Nothing is posted or scheduled.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from . import findings, formats, reel, voice
from .script import build


def _commit(root: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def _folder(root: Path, finding: findings.Finding) -> Path:
    stem = Path(finding.path).parent.name or Path(finding.path).stem.lower()
    return root / "posts" / "drafts" / "auto" / f"{stem}-{finding.key.lower()}-{finding.slug}"


def draft(root: Path, finding: findings.Finding, out: Path | None, make_reel: bool, voice_name: str,
          kokoro_dir: Path, rewrite: bool, video: bool = True) -> Path:
    script = build(finding, commit=_commit(root))
    if rewrite:
        from . import llm

        script, rejected = llm.rewrite(script)
        for line in rejected:
            print(f"kept the template for {line}", file=sys.stderr)
    problems = script.problems()
    if problems:
        raise SystemExit(f"{finding.ref}: refused, the draft says what the finding does not:\n  "
                         + "\n  ".join(problems))
    if not script.beats:
        raise SystemExit(f"{finding.ref}: nothing confirmed or likely to put in a reel")
    out = out or _folder(root, finding)
    out.mkdir(parents=True, exist_ok=True)
    durations = None
    if make_reel:
        rendered = reel.render(script, voice.get(voice_name, kokoro_dir), out, video=video)
        durations = rendered.durations
    (out / "script.md").write_text(formats.script_markdown(script, durations), encoding="utf-8")
    (out / "thread.md").write_text(formats.thread_markdown(script), encoding="utf-8")
    (out / "newsletter.md").write_text(formats.newsletter_markdown(script), encoding="utf-8")
    print(out)
    return out


def changed_since(root: Path, ref: str) -> list[findings.Finding]:
    """Findings that are new, or whose text changed, since a git commit."""
    out = []
    for finding in findings.find(root):
        try:
            old = subprocess.run(["git", "-C", str(root), "show", f"{ref}:{finding.path}"],
                                 capture_output=True, text=True, check=True).stdout
        except subprocess.CalledProcessError:
            old = ""
        before = {f.key: f.digest for f in findings.parse(old, finding.path)}
        if before.get(finding.key) != finding.digest:
            out.append(finding)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="studio", description=__doc__.split("\n")[0])
    parser.add_argument("--root", type=Path, default=Path("."), help="repository root")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    for name in ("draft", "new"):
        sub = commands.add_parser(name)
        if name == "draft":
            sub.add_argument("ref", help="finding as PATH#KEY, for example EDITORIAL.md#A")
            sub.add_argument("--out", type=Path)
        else:
            sub.add_argument("--since", required=True, help="git commit to compare with")
            sub.add_argument("--include-unverified", action="store_true")
        sub.add_argument("--reel", action="store_true", help="also render reel.mp4")
        sub.add_argument("--no-video", action="store_true", help="voice and captions only")
        sub.add_argument("--voice", choices=("kokoro", "silent"), default="kokoro")
        sub.add_argument("--kokoro-dir", type=Path, default=voice.DEFAULT_DIR)
        sub.add_argument("--rewrite", action="store_true",
                         help="let a language model reword the lines (needs an API key)")
    fetch = commands.add_parser("fetch-voice")
    fetch.add_argument("--dir", type=Path, default=voice.DEFAULT_DIR)
    args = parser.parse_args(argv)
    root = args.root.resolve()

    if args.command == "list":
        for finding in findings.find(root):
            print(f"{finding.ref:42} {finding.label:11} {finding.title}")
    elif args.command == "fetch-voice":
        print(voice.fetch_kokoro(args.dir))
    elif args.command == "draft":
        draft(root, findings.get(root, args.ref), args.out, args.reel, args.voice, args.kokoro_dir,
              args.rewrite, not args.no_video)
    else:
        chosen = [f for f in changed_since(root, args.since)
                  if args.include_unverified or f.label != "unverified"]
        if not chosen:
            print("no new or changed findings")
        for finding in chosen:
            draft(root, finding, None, args.reel, args.voice, args.kokoro_dir, args.rewrite,
                  not args.no_video)
    return 0


if __name__ == "__main__":
    sys.exit(main())
