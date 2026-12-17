"""Sauces installs in Claude Code, Copilot, Codex, Antigravity and Gemini CLI from one repo."""
import json
import re
import subprocess
import sys
import tomllib

import pytest

from conftest import REPO

CLAUDE = json.loads((REPO / ".claude-plugin/plugin.json").read_text())
MANIFESTS = {
    "codex": REPO / ".codex-plugin/plugin.json",
    "antigravity": REPO / ".antigravity-plugin/plugin.json",
    "gemini": REPO / "gemini-extension.json",
    "agent-plugins": REPO / "plugin.json",
}
SKILLS = sorted(p.parent.name for p in (REPO / "skills").glob("*/SKILL.md"))


@pytest.mark.parametrize("agent", sorted(MANIFESTS))
def test_manifest_matches_claude(agent):
    data = json.loads(MANIFESTS[agent].read_text())
    assert data["name"] == CLAUDE["name"] == "sauces"
    assert data["version"] == CLAUDE["version"]
    assert data["description"] == CLAUDE["description"]


def test_codex_manifest_and_marketplace():
    data = json.loads(MANIFESTS["codex"].read_text())
    assert data["skills"] == "./skills/"
    ui = data["interface"]
    assert len(ui["displayName"]) <= 30 and len(ui["shortDescription"]) <= 30
    for key in ("composerIcon", "logo"):
        assert (REPO / ui[key]).is_file()
    market = json.loads((REPO / ".agents/plugins/marketplace.json").read_text())
    [entry] = market["plugins"]
    assert entry["name"] == "sauces" and entry["source"] == {"source": "local", "path": "./"}
    assert entry["policy"]["installation"] == "AVAILABLE" and entry["category"]


def test_antigravity_manifest():
    data = json.loads(MANIFESTS["antigravity"].read_text())
    allowed = {"$schema", "name", "displayName", "description", "version", "logo", "author",
               "suggestedPrompts", "disabled", "skills", "homepage", "repository", "license",
               "keywords", "extensions"}
    assert set(data) <= allowed
    assert not data["displayName"].startswith(("Antigravity", "Gemini", "Claude", "Cursor"))
    assert (REPO / data["logo"]).is_file()


def test_gemini_command_per_skill():
    commands = sorted(p.stem for p in (REPO / "commands/sauces").glob("*.toml"))
    assert commands == SKILLS
    for name in SKILLS:
        cmd = tomllib.loads((REPO / f"commands/sauces/{name}.toml").read_text())
        assert cmd["description"]
        assert f"`{name}` skill" in cmd["prompt"] and "{{args}}" in cmd["prompt"]


def test_plugin_root_rule_everywhere():
    for path in sorted((REPO / "skills").glob("*/SKILL.md")):
        assert "Sauces plugin root, two folders above this file" in path.read_text(), path
    for path in sorted((REPO / "agents").glob("*.md")):
        assert "Sauces plugin root, one folder above this file" in path.read_text(), path


def test_readme_installs_every_agent():
    readme = (REPO / "README.md").read_text()
    for line in ("copilot plugin install sauces@sauces",
                 "codex plugin marketplace add siifii/sauces",
                 "agy plugin install https://github.com/siifii/sauces",
                 "gemini extensions install https://github.com/siifii/sauces"):
        assert line in readme


def test_agent_plugins_manifest_and_copilot_agents():
    data = json.loads((REPO / "plugin.json").read_text())
    assert data["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
    allowed = {"$schema", "name", "version", "description", "author", "homepage", "repository",
               "license", "keywords", "extensions"}
    assert set(data) <= allowed and set(data["author"]) <= {"name", "email", "url"}
    assert all(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", k) for k in data["keywords"])
    agents = sorted(p.stem for p in (REPO / "agents").glob("*.md"))
    copies = sorted(p.name.removesuffix(".agent.md") for p in (REPO / "com.github.copilot/agents").iterdir())
    assert copies == agents
    for name in agents:
        copy = REPO / f"com.github.copilot/agents/{name}.agent.md"
        # Real files: symlinks don't survive a default Git clone on Windows.
        assert copy.is_file() and not copy.is_symlink()
        assert "plugin root, two folders above this file" in copy.read_text()


def test_copilot_agents_in_sync():
    """Run `python3 -I scripts/dev/sync_copilot_agents.py` after editing agents/."""
    proc = subprocess.run([sys.executable, "-I", str(REPO / "scripts/dev/sync_copilot_agents.py"), "--check"],
                          capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
