"""Design-system mode: manifest schema, fixtures, skill text."""
import json

from conftest import REPO, run_script

FIX = REPO / "tests/data/sauces_design_system"
MANIFEST_SCHEMA = REPO / "skills/ingest/references/manifest-schema.json"
PLAN_SCHEMA = REPO / "skills/plan/references/plan-schema.json"


def read(rel):
    return (REPO / rel).read_text()


def check(schema, path):
    return run_script("check_json.py", str(schema), str(path)).returncode


def test_fixture_manifest_and_plan_validate():
    assert check(MANIFEST_SCHEMA, FIX / "manifest.json") == 0
    assert check(PLAN_SCHEMA, FIX / "plan.json") == 0


def test_manifest_schema_rejects_bad_mode_and_inferred(tmp_path):
    manifest = json.loads((FIX / "manifest.json").read_text())
    assert manifest["mode"] == "design-system"
    path = tmp_path / "manifest.json"
    manifest["mode"] = "bogus"
    path.write_text(json.dumps(manifest))
    assert check(MANIFEST_SCHEMA, path) == 1
    manifest["mode"] = "design-system"
    manifest["screens"][0]["states"][0]["inferred"] = "yes"
    path.write_text(json.dumps(manifest))
    assert check(MANIFEST_SCHEMA, path) == 1


def test_fixture_plan_has_no_screen_items():
    plan = json.loads((FIX / "plan.json").read_text())
    assert plan["items"] and all(i["level"] != "screen" for i in plan["items"])


def test_existing_sample_manifest_still_validates():
    sample = REPO / "tests/data/sauces_sample/manifest.json"
    assert check(MANIFEST_SCHEMA, sample) == 0


def test_button_sheet_example_is_complete():
    from PIL import Image

    desc = read("examples/designs/button-sheet/description.md")
    png = REPO / "examples/designs/button-sheet/src/button-sheet.png"
    assert png.is_file()
    w, h = Image.open(png).size
    assert f"{w} x {h}" in desc


REFS = {
    "ingest": ("component set", "variant", "inferred", "primary-md-disabled", "24", "Never invent"),
    "plan": ("atom", "molecule", "organism", "no `screen` items", "confirm:", "Confirm these components"),
    "build": ("Storybook", "SaucesGallery", "never wired into", "parameters alone", "add-files generated"),
    "verify": ("`new` or `extend`", "reuse", "not scored", "variant", "canvas"),
}


def test_stage_references_cover_rules():
    for stage, needles in REFS.items():
        text = read(f"skills/{stage}/references/design-system-mode.md")
        for needle in needles:
            assert needle in text, (stage, needle)
        assert "design-system-mode.md" in read(f"skills/{stage}/SKILL.md"), stage


def test_cook_handles_design_system_flag():
    cook = read("skills/cook/SKILL.md")
    for needle in ("--design-system", ".sauces/design-system", "rm -f .sauces/design-system"):
        assert needle in cook, needle
    assert "--design-system" in cook.split("---")[1]  # argument-hint in the frontmatter
