"""Static checks: Sauces asks whether brand colors match the design exactly."""
import json

from conftest import REPO, run_script

PLAN = REPO / "skills" / "plan"
BRAND = PLAN / "references" / "brand-colors.md"


def read(rel):
    return (REPO / rel).read_text()


def minimal_plan(brand_colors):
    return {
        "version": 1, "approved": False, "approved_by": None, "platform": "flutter",
        "items": [], "recommendations": [], "strings": [], "dependency_changes": [],
        "brand_colors": brand_colors,
    }


def check(tmp_path, plan):
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan))
    return run_script("check_json.py", str(PLAN / "references" / "plan-schema.json"), str(path))


def test_schema_accepts_brand_colors(tmp_path):
    r = check(tmp_path, minimal_plan({
        "precision": "approximate",
        "differences": [{"design_hex": "#0B6E4F", "maps_to": "colorScheme.primary",
                         "current_hex": None, "delta_e": None, "origin": "extracted",
                         "used_by": ["item-4"]}],
        "assets": [{"path": "assets/logo.svg", "colors": ["#0B6E4F", "#FAC800"]}],
        "provided": [{"hex": "#0A6D4E", "source": "typed by the person"}],
        "choice": "unanswered",
    }))
    assert r.returncode == 0, r.stdout + r.stderr


def test_schema_rejects_unknown_choice(tmp_path):
    r = check(tmp_path, minimal_plan({
        "precision": "exact", "differences": [], "assets": [], "choice": "maybe",
    }))
    assert r.returncode == 1


def test_plan_asks_first_and_never_approves_unanswered():
    skill = read("skills/plan/SKILL.md")
    assert "${CLAUDE_PLUGIN_ROOT}/skills/plan/references/brand-colors.md" in skill
    gate = skill[skill.index("**Otherwise** stop"):]
    assert gate.index("**Brand colors**") < gate.index("**Structure**")
    assert "Never approve while `unanswered`" in skill
    assert "set `brand_colors.choice` to `theme`" in skill  # eval mode


def test_brand_colors_reference():
    text = BRAND.read_text()
    for needle in ("**exact**", "**theme**", "read from PNG pixels", "pin-roles",
                   "Figma MCP", "extract_palette.py", "Plain \"approve\" while `unanswered`",
                   "keep their fills", "Eval mode"):
        assert needle in text, needle


def test_build_keeps_multicolor_svg_fills():
    assert "brand-colors.md" in read("skills/build/SKILL.md")
    for platform in ("flutter", "android-compose", "kmp-cmp", "ios-swiftui", "react-native",
                     "web-react", "web-vue", "web-svelte", "web-html"):
        text = read(f"skills/build/references/{platform}.md")
        assert "multi-color logo or illustration" in text, platform


def test_design_session_asks_for_exact_brand_colors():
    interview = read("skills/design/references/interview.md")
    assert "Should the app match them exactly" in interview
    skill = read("skills/design/SKILL.md")
    assert "answers.brand_colors" in skill and "locked" in skill
    schema = json.loads(read("skills/design/references/identity-schema.json"))
    assert "exact" in schema["properties"]["colors"]["properties"]["brand"]["properties"]
