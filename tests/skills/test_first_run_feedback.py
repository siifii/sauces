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


def test_ingest_asks_for_design_facts_without_figma():
    text = read("skills/ingest/references/design-facts.md")
    for needle in ("A Figma link", "Brand colors", "Fonts", "Theme", "Icons and logo",
                   "1× exports", ".sauces/design-facts.json", '`origin: "provided"`',
                   "never a silent system font", "follow-design", "Corner radius",
                   "`#RRGGBB`", "rgb()", "tokens.radii", "weights", "type_scale",
                   "doesn't count"):
        assert needle in text, needle
    assert "design-facts.md" in read("skills/ingest/SKILL.md")
    import json
    schema = json.loads(read("skills/ingest/references/manifest-schema.json"))
    colors = schema["properties"]["tokens"]["properties"]["colors"]["items"]["properties"]
    assert "provided" in colors["origin"]["enum"]


def test_verify_asks_about_blockers_and_never_calls_it_done():
    verify = read("skills/verify/SKILL.md")
    assert "skills/verify/references/blockers.md" in verify
    assert "Never call it done while any are" in verify
    assert "is theirs to match: correct it to the design" in verify
    blockers = read("skills/verify/references/blockers.md")
    for needle in ("Font", "Title style", "height", "Icons", "`all`, or `none`", "Eval mode"):
        assert needle in blockers, needle


def test_plan_extends_kept_components_with_a_parameter():
    assert "whose default is today's value" in read("skills/plan/references/matching.md")


def test_build_previews_use_the_catalog_and_given_fonts():
    build = read("skills/build/SKILL.md")
    assert "Previews too" in build and ".sauces/design-facts.json" in build


def test_ingest_asks_for_assets_once_by_name():
    text = read("skills/ingest/references/asset-inventory.md")
    for needle in ("never once per screen", ".sauces/asset-inventory.json", '"asset": "<name>"',
                   '`answer: "provided"`', '`answer: "stand-in"`', "not eval mode",
                   "Ask only about entries whose `answer` is `null`", "use stand-ins for the rest"):
        assert needle in text, needle
    assert "asset-inventory.md" in read("skills/ingest/SKILL.md")
    assert "asset-inventory.json" in read("skills/plan/references/matching.md")


def test_session_fixes_from_real_use():
    cook = read("skills/cook/SKILL.md")
    assert "a note for this run, never a path" in cook
    assert "Pasted CSS" in cook and "~/Downloads" in cook
    facts = read("skills/ingest/references/design-facts.md")
    for needle in ("## Pasted CSS", "var(--Text-text-display, #1F2A37)", "118%", "`.zip`", "only the weights the design uses"):
        assert needle in facts, needle
    assert "## Covers and boards" in read("skills/ingest/references/images.md")
    assert "Covers and boards" in read("skills/ingest/SKILL.md")
    assert "conventions.guides" in read("skills/scan-project/SKILL.md")
    assert "conventions.guides" in read("skills/build/SKILL.md")
    assert "conventions.guides" in read("skills/plan/references/matching.md")
    import json
    schema = json.loads(read("skills/scan-project/references/profile-schema.json"))
    conv = schema["properties"]["projects"]["items"]["properties"]["conventions"]["properties"]
    assert conv["guides"]["items"]["required"] == ["path", "about"]
