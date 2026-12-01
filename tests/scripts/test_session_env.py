"""session_env.py: the SessionStart hook that puts ~/.sauces-venv on PATH for the session."""
import json
import os

from conftest import REPO, run_script


def run(tmp_path, venv_exists=True, env_file=True):
    venv = tmp_path / "venv"
    if venv_exists:
        (venv / "bin").mkdir(parents=True)
        (venv / "bin" / "python3").write_text("")
    target = tmp_path / "env.sh"
    env = {**os.environ, "SAUCES_VENV": str(venv)}
    env.pop("CLAUDE_ENV_FILE", None)
    if env_file:
        env["CLAUDE_ENV_FILE"] = str(target)
    r = run_script("session_env.py", env=env)
    return r, target, venv


def test_exports_venv_bin_when_present(tmp_path):
    r, target, venv = run(tmp_path)
    assert r.returncode == 0, r.stderr
    assert target.read_text() == f'export PATH="{venv}/bin:$PATH"\n'


def test_appends_and_is_idempotent(tmp_path):
    r, target, venv = run(tmp_path)
    target.write_text("export FOO=1\n" + target.read_text())
    env = {**os.environ, "SAUCES_VENV": str(venv), "CLAUDE_ENV_FILE": str(target)}
    run_script("session_env.py", env=env)
    assert target.read_text() == f'export FOO=1\nexport PATH="{venv}/bin:$PATH"\n'


def test_no_venv_writes_nothing(tmp_path):
    r, target, _ = run(tmp_path, venv_exists=False)
    assert r.returncode == 0 and not target.exists()


def test_no_env_file_is_a_quiet_no_op(tmp_path):
    r, target, _ = run(tmp_path, env_file=False)
    assert r.returncode == 0 and r.stdout == "" and not target.exists()


def test_help():
    r = run_script("session_env.py", "--help")
    assert r.returncode == 0 and "CLAUDE_ENV_FILE" in r.stdout and ".sauces-venv" in r.stdout


def test_plugin_hooks_file():
    data = json.loads((REPO / "hooks/hooks.json").read_text())
    [entry] = data["hooks"]["SessionStart"]
    [hook] = entry["hooks"]
    assert hook["type"] == "command" and "args" not in hook
    assert hook["command"] == "\"${CLAUDE_PLUGIN_ROOT}/hooks/session-start.sh\""
    script = REPO / "hooks/session-start.sh"
    assert os.access(script, os.X_OK)
    assert 'python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/session_env.py"' in script.read_text()


def test_cook_checks_python_libraries_first():
    cook = (REPO / "skills/cook/SKILL.md").read_text()
    assert "${CLAUDE_PLUGIN_ROOT}/skills/cook/references/python-setup.md" in cook
    ref = (REPO / "skills/cook/references/python-setup.md").read_text()
    for needle in ('import PIL, numpy', "~/.sauces-venv", "pip install pillow numpy",
                   "eval-approve", "Restart", "Never install"):
        assert needle in ref, needle
