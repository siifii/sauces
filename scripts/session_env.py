#!/usr/bin/env python3
"""SessionStart hook: put Sauces' Python environment on PATH for the session (Sauces).

Stdlib only. When ~/.sauces-venv/bin/python3 exists (override the folder with
SAUCES_VENV) and Claude Code provides CLAUDE_ENV_FILE, append one line

    export PATH="<venv>/bin:$PATH"

to that file, so every later Bash command in the session finds the venv's python3
with Pillow and numpy. Writes nothing when the venv is missing, when CLAUDE_ENV_FILE
is unset, or when the line is already there. Always exits 0 and prints nothing, so a
session never fails to start because of it. The venv is created by cook's first-run
check (skills/cook/references/python-setup.md).
"""
import argparse
import os
import sys
from pathlib import Path


def main(argv=None):
    argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                            epilog=__doc__.split("\n\n", 1)[1],
                            formatter_class=argparse.RawDescriptionHelpFormatter).parse_args(argv)
    try:
        venv = Path(os.environ.get("SAUCES_VENV") or Path.home() / ".sauces-venv")
        env_file = os.environ.get("CLAUDE_ENV_FILE")
        if not env_file or not (venv / "bin" / "python3").exists():
            return 0
        line = f'export PATH="{venv}/bin:$PATH"\n'
        path = Path(env_file)
        if path.exists() and line in path.read_text(encoding="utf-8", errors="replace"):
            return 0
        with path.open("a", encoding="utf-8") as f:
            f.write(line)
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
