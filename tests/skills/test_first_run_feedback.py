"""Static checks for first-run feedback: version notice, design-first question,
screen picking, cheaper analysis and the short approval message."""
import re

from conftest import REPO


def read(rel):
    return (REPO / rel).read_text()


def test_cook_and_design_print_the_version():
    for rel in ("skills/cook/SKILL.md", "skills/design/SKILL.md"):
        assert "scripts/version_check.py" in read(rel), rel
    assert "claude plugin update sauces@sauces" in read("README.md")


def test_design_asks_for_existing_designs_before_writing():
    text = read("skills/design/SKILL.md")
    assert "Do you already have a design anywhere" in text
    assert "before writing any file" in text and "invoke `sauces:cook`" in text


def test_ingest_picks_screens_and_caches_layouts():
    images = read("skills/ingest/references/images.md")
    for needle in ("## Choosing screens", ".sauces/screens.json", "\"deferred\": true",
                   "--lite", "## Layout cache", ".sauces/layout-cache/",
                   "once per screen", "more than 6 states"):
        assert needle in images, needle
    assert "once per picked screen" in read("skills/ingest/SKILL.md")


def test_design_analyst_is_sonnet_and_per_screen():
    text = read("agents/design-analyst.md")
    front = text.split("---")[1]
    assert re.search(r"^model: sonnet$", front, re.M)
    assert '"states": [' in text and "visual_diff.py" in text and "regions" in text


def test_deferred_screens_flow():
    assert "deferred: true" in read("skills/plan/SKILL.md")
    cook = read("skills/cook/SKILL.md")
    assert "--screens <ids|all>" in cook and "reset-from ingest" in cook
    assert "Screens still deferred" in cook


def test_short_approval_message():
    plan = read("skills/plan/SKILL.md")
    gate = plan[plan.index("**Otherwise** stop"):plan.index("Then end your turn.")]
    assert "Details: `.sauces/plan.md`" in gate
    assert "Changes to existing code**, always in full" in gate
    assert len(gate.split()) < 300
