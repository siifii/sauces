# Cook: Python libraries check

Sauces' helper scripts need Pillow and numpy. Check once, before the first stage:

```bash
python3 -I -c "import PIL, numpy"
```

Exit 0: continue. Outside Claude Code there is no SessionStart hook: if `~/.sauces-venv/bin/python3 -I -c "import PIL, numpy"` succeeds, run every Sauces script with `~/.sauces-venv/bin/python3 -I` in place of `python3 -I` and continue. Otherwise:

1. **The venv exists but this session can't see it** (`~/.sauces-venv/bin/python3 -I -c "import PIL, numpy"` succeeds): Sauces' SessionStart hook puts it on PATH when a session starts, so this session started before it existed or the hook couldn't run. Say: "Sauces' Python libraries are installed in ~/.sauces-venv but this session started without them. Restart Claude Code in this folder (or start it with `PATH="$HOME/.sauces-venv/bin:$PATH" claude`) and run `/sauces:cook` again." Stop.
2. **No venv:** explain in one line that Sauces needs two image libraries (Pillow and numpy) and offers to install them in their own folder, `~/.sauces-venv`, without touching the system Python. Ask: "Set them up now?" Never install without a yes. On yes:

   ```bash
   python3 -m venv ~/.sauces-venv && ~/.sauces-venv/bin/pip install pillow numpy
   ```

   Then check `~/.sauces-venv/bin/python3 -I -c "import PIL, numpy"`. On success, say: "Installed. Restart Claude Code in this folder and run `/sauces:cook` again; from then on Sauces finds them by itself." (The new PATH only reaches sessions that start after the venv exists.) Outside Claude Code, don't ask for a restart: continue with `~/.sauces-venv/bin/python3 -I`. Stop. On failure, show pip's error and stop.
3. **Eval mode** (`.sauces/eval-approve` exists): never install. Say that Pillow and numpy are missing and stop.

Never install with `pip install --user`, `--break-system-packages` or `sudo`.
