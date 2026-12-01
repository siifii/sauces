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
            "placeholder-text", "same-tokens", "same-layout", "physical-direction",
            "unparsed-token"]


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


# ------------------------------------------------------------------ pipeline wiring

import shutil
import subprocess


def read(rel):
    return (REPO / rel).read_text()


def head_words(rel):
    old = subprocess.run(["git", "show", f"main:{rel}"], cwd=REPO, capture_output=True, text=True).stdout
    return len(old.split())


def test_cook_offers_design_session_and_uses_approved_screens():
    cook = read("skills/cook/SKILL.md")
    assert "Give me the design: `/sauces:cook <figma-url | file | folder>...`" in cook
    assert "/sauces:design" in cook
    assert ".sauces/identity/approved" in cook


def test_ingest_reads_identity_exactly():
    ingest = read("skills/ingest/SKILL.md")
    assert "${CLAUDE_PLUGIN_ROOT}/skills/ingest/references/identity.md" in ingest
    ref = read("skills/ingest/references/identity.md")
    for needle in ("identity.json", "exactly", ".html", "not estimated from pixels"):
        assert needle in ref, needle


def test_build_uses_voice_and_fonts():
    build = read("skills/build/SKILL.md")
    assert "${CLAUDE_PLUGIN_ROOT}/skills/build/references/identity.md" in build
    ref = read("skills/build/references/identity.md")
    for needle in ("voice", "license", "pubspec.yaml", "res/font", "Info.plist",
                   "composeResources/font", "expo-font", "next/font", "@font-face"):
        assert needle in ref, needle


def test_scaffold_prefills_platform_from_session():
    assert "identity/session.json" in read("skills/scaffold/SKILL.md")


def test_design_notices_design_files_in_project():
    text = SKILL.read_text()
    assert "Look for design files before interviewing" in text
    for needle in ("*.fig", "*.pdf", "figma.com", "design/"):
        assert needle in text, needle


def test_design_saves_platform_as_scaffold_ids():
    text = SKILL.read_text()
    assert "answers.platform" in text and '"platform": ["flutter"]' in text
    interview = (REFS / "interview.md").read_text()
    for needle in ("scaffold ID", "flutter", "ios", "android", "kmp", "react-native", "react", "vue", "html"):
        assert needle in interview, needle
    assert "scaffold argument" in read("skills/scaffold/SKILL.md")


@pytest.mark.parametrize("rel", ["skills/ingest/SKILL.md", "skills/build/SKILL.md"])
def test_long_skills_grow_by_a_pointer_only(rel):
    assert len(read(rel).split()) - head_words(rel) <= 40


def sample_with_identity(tmp_path):
    d = tmp_path / "s"
    shutil.copytree(REPO / "tests/data/sauces_sample", d)
    (d / "identity").mkdir()
    shutil.copy(SAMPLE, d / "identity" / "identity.json")
    (d / "identity" / "brief.md").write_text("# Brief\n\n- Feeling: \"warm, homemade, unhurried\"\n")
    return d


def render_report(d, tmp_path):
    out = tmp_path / "r.html"
    r = run_script("report_render.py", "--sauces-dir", str(d), "-o", str(out))
    assert r.returncode == 0, r.stdout + r.stderr
    return out.read_text()


def test_report_identity_section(tmp_path):
    html = render_report(sample_with_identity(tmp_path), tmp_path)
    assert 'id="identity"' in html and '<a href="#identity">Identity</a>' in html
    section = html.split('id="identity"', 1)[1].split("</section>", 1)[0]
    for needle in ("Bakery paper", "warm, homemade, unhurried", "#8A4B2A", "brand", "Fraunces",
                   "OFL-1.1", "Talk like the person behind the counter.",
                   "Bread is out of the oven at seven.", "class=\"swatch\""):
        assert needle in section, needle


def test_report_identity_escapes_html(tmp_path):
    d = sample_with_identity(tmp_path)
    data = json.loads((d / "identity/identity.json").read_text())
    data["name"] = "<script>x</script>"
    (d / "identity/identity.json").write_text(json.dumps(data))
    html = render_report(d, tmp_path)
    assert "<script>x</script>" not in html and "&lt;script&gt;" in html


def test_report_without_identity_has_no_identity_section(tmp_path):
    html = render_report(REPO / "tests/data/sauces_sample", tmp_path)
    assert 'id="identity"' not in html


def test_manifest_accepts_identity_origin(tmp_path):
    manifest = json.loads((REPO / "tests/data/sauces_sample/manifest.json").read_text())
    manifest["tokens"]["colors"] = [{"hex": "#8A4B2A", "name": "brand", "origin": "identity",
                                     "modes": {"dark": "#D9A27E"}}]
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(manifest))
    schema = REPO / "skills/ingest/references/manifest-schema.json"
    r = run_script("check_json.py", str(schema), str(path))
    assert r.returncode == 0, r.stdout


def test_report_palette_counts_identity_colors(tmp_path):
    d = sample_with_identity(tmp_path)
    manifest = json.loads((d / "manifest.json").read_text())
    manifest["tokens"]["colors"] = [{"hex": "#8A4B2A", "name": "brand", "origin": "identity"},
                                    {"hex": "#F6EFE6", "name": "surface", "origin": "identity"}]
    (d / "manifest.json").write_text(json.dumps(manifest))
    html = render_report(d, tmp_path)
    assert "2 of 2 colors from the design session" in html
    assert "sampled from pixels" not in html


# ------------------------------------------------------------------ final-review fixes

def test_identity_accepts_kept_contrast_pairs(tmp_path):  # I-9
    ok = mutate(lambda d: d.update(accepted_contrast=["text/surface"]))
    assert validate(ok, tmp_path).returncode == 0
    bad = mutate(lambda d: d.update(accepted_contrast=["brand/text"]))
    assert validate(bad, tmp_path).returncode == 1


def section_text(text, heading):
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def test_screens_branch_runs_before_the_existing_design_question():  # I-6
    step0 = section_text(SKILL.read_text(), "## 0. Existing design and resume")
    assert step0.index("--screens") < step0.index("Design from scratch anyway?")
    assert ".sauces/identity/approved" in step0  # our own output is not "a design"


def test_rerun_after_approval_asks_and_archives():  # I-7
    step0 = section_text(SKILL.read_text(), "## 0. Existing design and resume")
    assert "`approved`" in step0 and ".sauces/identity/archive/" in step0
    assert "add screens" in step0


def test_rtl_render_has_a_defined_name_and_is_checked():  # I-8
    skill = SKILL.read_text()
    assert "<screen>@<width>--<state>.rtl.png" in skill
    ingest = read("skills/ingest/references/identity.md")
    assert ".rtl.png" in ingest and "RTL reference" in ingest


def test_kept_low_contrast_is_recorded_and_passed_to_the_check():  # I-9
    skill = SKILL.read_text()
    assert "accepted_contrast" in skill and "--accept" in skill
    hard_rules = section_text(skill, "## Hard rules")
    assert "accepted_contrast" in hard_rules


def test_build_bundles_session_fonts_as_assets():  # live run: fonts missing cost fidelity
    ref = read("skills/build/references/identity.md")
    assert "approved in the design session" in ref
    assert "asset, not a package" in ref
    assert "github.com/google/fonts" in ref


def test_features_become_later_screens():  # found in a live trial: answers came as features
    interview = (REFS / "interview.md").read_text()
    assert "answers.features" in interview and "screens to design later" in interview
    skill = SKILL.read_text()
    hand_off = section_text(skill, "## 7. Hand-off")
    assert "answers.features" in hand_off and "--screens" in hand_off
