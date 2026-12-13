"""Connect Figma: offered with consent, never in eval mode, never bundled."""
from conftest import REPO

FIGMA = (REPO / "skills/ingest/references/figma.md").read_text()
SKILL = (REPO / "skills/ingest/SKILL.md").read_text()


def test_connect_figma_flow_is_documented():
    assert "### Connect Figma" in FIGMA
    assert "Connect Figma" in SKILL
    for needle in (
        "claude mcp add -s user --transport http figma https://mcp.figma.com/mcp",
        "claude mcp add --transport http figma https://mcp.figma.com/mcp",
        "claude mcp list",
        "only after the person picked 1 or 2",
        "`/mcp`",
        "Restart Claude Code",
    ):
        assert needle in FIGMA, needle


def test_connect_figma_never_runs_in_eval_mode():
    eval_line = next(line for line in FIGMA.splitlines() if "**Eval mode**" in line)
    assert "never ask and never run `claude mcp`" in eval_line


def test_connect_figma_adds_nothing_else():
    assert "no `.mcp.json`, no settings edits, no Figma token" in FIGMA
    assert not (REPO / ".mcp.json").exists()
