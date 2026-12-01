#!/usr/bin/env python3
"""Build the Claude plugin directory submission of Sauces.

The directory refuses repo-only material (examples/, tests/, CLAUDE.md, docs,
dev tooling, big binaries). This copies just the plugin users install into OUT,
which CI publishes as the `directory` branch that the portal points at.

Usage: python3 -I scripts/dev/build_directory.py [--out DIR]
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Whole folders and files the installed plugin needs.
INCLUDE = [
    ".claude-plugin/plugin.json",
    ".claude-plugin/icon.png",
    "skills",
    "agents",
    "hooks",
    "assets",
    "README.md",
    "LICENSE",
    "CHANGELOG.md",
]
# Runtime helpers only: scripts/*.py, minus repo-only tooling.
SCRIPTS_EXCLUDE = {"eval.py"}
# Single files outside those folders that skills copy into users' projects.
EXTRA_FILES = ["examples/targets/web-html/i18n.js"]
MAX_BYTES = 5 * 1024 * 1024  # the portal refuses any file over 5 MB
SKIP_NAMES = {"__pycache__", ".DS_Store"}


def _ignore(_dir: str, names: list[str]) -> set[str]:
    return {n for n in names if n in SKIP_NAMES or n.endswith(".pyc")}


def build(out: Path) -> list[Path]:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for rel in INCLUDE:
        src = ROOT / rel
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dst, ignore=_ignore)
        else:
            shutil.copy2(src, dst)
    (out / "scripts").mkdir()
    for py in sorted((ROOT / "scripts").glob("*.py")):
        if py.name not in SCRIPTS_EXCLUDE:
            shutil.copy2(py, out / "scripts" / py.name)
    for rel in EXTRA_FILES:
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dst)
    return [p for p in out.rglob("*") if p.is_file() and p.stat().st_size > MAX_BYTES]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--out", type=Path, default=ROOT / "build" / "directory",
                   help="output folder, replaced on each run (default: %(default)s)")
    args = p.parse_args()
    too_big = build(args.out.resolve())
    if too_big:
        for f in too_big:
            print(f"over 5 MB: {f}", file=sys.stderr)
        return 1
    print(f"Built directory submission in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
