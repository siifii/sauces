"""Design session (/sauces:design): identity schema, sample brief, skill text and wiring."""
import copy
import json

import pytest

from conftest import REPO, run_script

SCHEMA = REPO / "skills/design/references/identity-schema.json"
SAMPLE = REPO / "tests/data/identity/bakery.json"
BRIEF = REPO / "examples/briefs/bakery/brief.md"


def validate(data, tmp_path):
    path = tmp_path / "identity.json"
    path.write_text(json.dumps(data))
    return run_script("check_json.py", str(SCHEMA), str(path))


def sample():
    return json.loads(SAMPLE.read_text())


def test_sample_identity_is_valid(tmp_path):
    r = validate(sample(), tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr


def mutate(fn):
    data = copy.deepcopy(sample())
    fn(data)
    return data


@pytest.mark.parametrize("name,fn", [
    ("missing on-brand", lambda d: d["colors"].pop("on-brand")),
    ("color not hex", lambda d: d["colors"]["brand"].update(light="beige")),
    ("six voice rules", lambda d: d["voice"].update(rules=d["voice"]["rules"] * 2)),
    ("two voice rules", lambda d: d["voice"].update(rules=d["voice"]["rules"][:2])),
    ("empty icon set", lambda d: d["icons"].update(set="")),
    ("unknown top-level key", lambda d: d.update(logo="logo.svg")),
    ("no reasons", lambda d: d.update(reasons=[])),
    ("bad elevation", lambda d: d["shape"].update(elevation="glow")),
])
def test_invalid_identities_fail(tmp_path, name, fn):
    r = validate(mutate(fn), tmp_path)
    assert r.returncode == 1, (name, r.stdout + r.stderr)


def test_required_color_roles_in_schema():
    schema = json.loads(SCHEMA.read_text())
    roles = schema["properties"]["colors"]["required"]
    assert roles == ["brand", "on-brand", "surface", "surface-variant", "text", "text-variant",
                     "outline", "error", "success"]


def test_bakery_brief():
    text = BRIEF.read_text().lower()
    for needle in ("beige", "minimal", "ar"):
        assert needle in text, needle


SKILL = REPO / "skills/design/SKILL.md"
REFS = REPO / "skills/design/references"
RULE_IDS = ["gradient-text", "default-ai-gradient", "colored-glow", "glass-overuse", "emoji-text",
            "tracked-uppercase", "all-pill", "decorative-animation", "low-contrast", "small-target",
            "placeholder-text", "same-tokens", "same-layout"]


def frontmatter_and_body(path):
    text = path.read_text()
    _, fm, body = text.split("---", 2)
    return fm, body


def test_design_skill_frontmatter():
    fm, _ = frontmatter_and_body(SKILL)
    assert "name: design" in fm
    assert "description: This skill should be used when" in fm
    for phrase in ('"design a new app"', '"I don\'t have a design"', '"help me design the UI"',
                   '"design session"', '"/sauces:design"'):
        assert phrase in fm, phrase
    hint = next(line for line in fm.splitlines() if line.startswith("argument-hint:"))
    for flag in ("--quick", "--deep", "--screens"):
        assert flag in hint, flag


def test_design_skill_length():
    _, body = frontmatter_and_body(SKILL)
    assert len(body.split()) <= 2000


@pytest.mark.parametrize("needle", [
    "only when there is no design", "cook-sources.json", "manifest.json",
    "Design from scratch anyway?",                      # Review Focus 1
    "session.json", "resume",                           # Review Focus 2
    "rtl", "RTL render",                                # Review Focus 3
    "design_check.py", "eval-approve", "eval-brief.md", "direction 1",
    "npx", "Node", "logo", "extract_palette.py", "Build it now?",
    "${CLAUDE_PLUGIN_ROOT}/skills/design/references/identity-schema.json",
    "check_json.py", "--screens",
])
def test_design_skill_mentions(needle):
    assert needle in SKILL.read_text(), needle


@pytest.mark.parametrize("ref,needles", [
    ("interview.md", ["one question", "quick", "deep", "5 questions", "three words",
                      "never copied", "play back"]),
    ("directions.md", ["3 directions", "cite the brief", "390", "1440", "web-capture.md",
                       "playwright@1.61.1", "lorem", "round-", "index.html", "--directions"]),
    ("anti-generic.md", RULE_IDS + ["trace back to the brief", "nearest passing",
                                    "the person decides", "memorable"]),
])
def test_design_references(ref, needles):
    text = (REFS / ref).read_text()
    for needle in needles:
        assert needle in text, (ref, needle)


def test_design_skill_paths_use_plugin_root():
    for path in [SKILL, *REFS.glob("*.md")]:
        text = path.read_text()
        assert "/Users/" not in text and "docs/superpowers" not in text, path
