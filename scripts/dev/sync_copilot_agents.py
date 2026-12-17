#!/usr/bin/env python3
"""Copy Sauces' agents into the folder GitHub Copilot loads them from.

Copilot reads agents from com.github.copilot/agents/<name>.agent.md. These are
real files, not symlinks, because symlinks don't survive a default Git clone
on Windows. agents/<name>.md stays the source of truth: edit it there and run
this script (CI runs it on every push to main and commits the result).

The only change in a copy is where the plugin root is: the copy sits two
folders below the root instead of one.

Usage: python3 -I scripts/dev/sync_copilot_agents.py [--check]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "agents"
DEST = ROOT / "com.github.copilot" / "agents"

ROOT_HINT = "the Sauces plugin root, one folder above this file"
COPY_HINT = "the Sauces plugin root, two folders above this file"


def render(source: Path) -> str:
    text = source.read_text(encoding="utf-8")
    if ROOT_HINT not in text:
        raise SystemExit(f"{source.relative_to(ROOT)}: missing the plugin-root sentence ({ROOT_HINT!r})")
    return text.replace(ROOT_HINT, COPY_HINT)


def expected() -> dict[str, str]:
    return {f"{p.stem}.agent.md": render(p) for p in sorted(SRC.glob("*.md"))}


def stale(want: dict[str, str]) -> list[str]:
    """Names in DEST that are missing, wrong, symlinks, or have no source."""
    bad = []
    for name, text in want.items():
        path = DEST / name
        if path.is_symlink() or not path.is_file() or path.read_text(encoding="utf-8") != text:
            bad.append(name)
    if DEST.is_dir():
        bad += sorted(p.name for p in DEST.iterdir() if p.name not in want)
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true",
                    help="change nothing; exit 1 and list the files that are out of date")
    args = ap.parse_args(argv)

    want = expected()
    bad = stale(want)
    if args.check:
        for name in bad:
            print(f"out of date: com.github.copilot/agents/{name}", file=sys.stderr)
        return 1 if bad else 0

    DEST.mkdir(parents=True, exist_ok=True)
    for name in bad:
        path = DEST / name
        if path.is_symlink() or path.exists():
            path.unlink()
        if name in want:
            path.write_text(want[name], encoding="utf-8", newline="\n")
        print(f"{'wrote' if name in want else 'removed'} com.github.copilot/agents/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
