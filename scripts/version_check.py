#!/usr/bin/env python3
"""Print the installed Sauces version and whether a newer release exists (Sauces).

Stdlib only. Reads the version from .claude-plugin/plugin.json next to this
script. At most once a day it asks the public repository for its release tags
(`git ls-remote --tags`, 5 s timeout, nothing sent but the request) and caches
the answer in <root>/.sauces/version-check.json. Prints one line:

    Sauces v0.5.0
    Sauces v0.4.0 (v0.5.0 is out: update with `claude plugin marketplace update sauces && claude plugin update sauces@sauces` and restart Claude Code, or turn on auto-update in /plugin > Marketplaces)

No network, no git, or a slow answer: prints the installed version only.
It also writes <root>/.sauces/.gitignore (ignoring the whole folder) when missing,
so Sauces' renders and caches never get committed; the project's .gitignore is never
edited. --latest TAG skips the network (tests). Always exits 0, so cook never stops on it.
"""
import argparse
import json
import re
import subprocess
import time
from pathlib import Path

REPO_URL = "https://github.com/siifii/sauces"
DAY = 24 * 3600
UPDATE = ("update with `claude plugin marketplace update sauces && claude plugin update "
          "sauces@sauces` and restart Claude Code, or turn on auto-update in /plugin > Marketplaces")


def parse(v):
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", v.strip())
    return tuple(int(x) for x in m.groups()) if m else None


def installed():
    manifest = Path(__file__).resolve().parent.parent / ".claude-plugin" / "plugin.json"
    try:
        return json.loads(manifest.read_text())["version"]
    except (OSError, ValueError, KeyError):
        return "unknown"


def remote_latest():
    try:
        out = subprocess.run(["git", "ls-remote", "--tags", "--refs", REPO_URL],
                             capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    tags = [t for t in (line.rsplit("/", 1)[-1] for line in out.splitlines()) if parse(t)]
    return max(tags, key=parse) if tags else None


IGNORE = """# Sauces' working files (renders, diffs, caches, plan). Not for version control.
# To track them, delete this file and create .gitignore-off next to it.
*
"""


def ensure_ignored(root):
    """Same as sauces_state.py: keep <root>/.sauces/ out of git without editing the
    project's .gitignore. Runs first in cook and design, before anything is written."""
    folder = Path(root) / ".sauces"
    try:
        folder.mkdir(exist_ok=True)
        if not (folder / ".gitignore").exists() and not (folder / ".gitignore-off").exists():
            (folder / ".gitignore").write_text(IGNORE)
    except OSError:
        pass


def latest(root):
    cache = Path(root) / ".sauces" / "version-check.json"
    try:
        data = json.loads(cache.read_text())
        if time.time() - data["checked_at"] < DAY:
            return data["latest"]
    except (OSError, ValueError, KeyError, TypeError):
        pass
    tag = remote_latest()
    if tag:
        try:
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps({"checked_at": time.time(), "latest": tag}) + "\n")
        except OSError:
            pass
    return tag


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 epilog=__doc__.split("\n\n", 1)[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".", help="target project (default .)")
    ap.add_argument("--latest", help="use this tag as the latest release (no network)")
    args = ap.parse_args(argv)
    ensure_ignored(args.root)
    mine = installed()
    line = f"Sauces v{mine}"
    new = args.latest or latest(args.root)
    if new and parse(mine) and parse(new) and parse(new) > parse(mine):
        line += f" (v{new.lstrip('v')} is out: {UPDATE})"
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
