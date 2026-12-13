"""Static checks: optional extras after build, and the guide skill."""
import re

from conftest import REPO


def read(rel):
    return (REPO / rel).read_text()


def test_cook_asks_for_extras_and_never_invents_output():
    cook = read("skills/cook/SKILL.md")
    assert "${CLAUDE_PLUGIN_ROOT}/skills/cook/references/extras.md" in cook
    assert "Never add output nobody asked for" in cook
    assert "`skip verify`" in cook and "`skip report`" in cook
    assert "--with <list>" in cook


def test_extras_reference():
    text = read("skills/cook/references/extras.md")
    for needle in ("verify-quick", "`report`", "`guide`", "`demo`", "`all` or `none`",
                   "sauces_state.py\" skip verify", ".sauces/extras.json",
                   "Eval mode: `[\"verify\", \"report\"]`"):
        assert needle in text, needle


def test_guide_skill_frontmatter_and_outputs():
    text = read("skills/guide/SKILL.md")
    front = text.split("---")[1]
    assert re.search(r"^name: guide$", front, re.M)
    assert "\"make a cheat sheet\"" in front and "\"make a demo\"" in front
    for needle in ("ui-components.md", "<!-- sauces:guide -->", "## Cheat sheet",
                   "<!-- sauces:components -->", "AGENTS.md", "CLAUDE.md",
                   ".github/copilot-instructions.md", "Create none of these files",
                   "${CLAUDE_PLUGIN_ROOT}/skills/guide/references/demo.md"):
        assert needle in text, needle


def test_demo_covers_every_platform_and_never_ships():
    text = read("skills/guide/references/demo.md")
    for platform in ("flutter", "android-compose", "ios-swiftui", "kmp-cmp", "react-native",
                     "web-react", "web-vue", "web-svelte", "web-html"):
        assert f"| `{platform}` |" in text, platform
    for needle in ("main_gallery.dart", "#if DEBUG", "notFound()", "Never install a preview tool"):
        assert needle in text, needle


def test_readme_lists_guide():
    assert "/sauces:guide" in read("README.md")


PLATFORMS = ("flutter", "android-compose", "ios-swiftui", "kmp-cmp", "react-native",
             "web-react", "web-vue", "web-svelte", "web-html")


def test_tests_extra_is_offered_and_wired():
    extras = read("skills/cook/references/extras.md")
    assert "| `tests` |" in extras and "`sauces:tests`" in extras and "**tests**" in extras
    assert "`/sauces:tests`" in extras
    assert "tests (if chosen)" in read("skills/cook/SKILL.md")
    assert "/sauces:tests" in read("README.md")


def test_tests_skill_rules():
    text = read("skills/tests/SKILL.md")
    front = text.split("---")[1]
    assert re.search(r"^name: tests$", front, re.M)
    assert "\"add UI tests\"" in front and "\"write screenshot tests\"" in front
    for needle in ("`passed: true`", "only after the person says yes", "In eval mode, add none",
                   "conventions.guides", "No hard-coded user-facing strings", "run the verify/compare command twice",
                   "Never weaken an assertion", "add-files generated",
                   "${CLAUDE_PLUGIN_ROOT}/skills/tests/references/<platform>.md"):
        assert needle in text, needle


def test_tests_references_cover_every_platform():
    for platform in PLATFORMS:
        ref = read(f"skills/tests/references/{platform}.md")
        for section in ("## Screenshots", "## Flows", "## Accessibility", "## Run"):
            assert section in ref, (platform, section)
