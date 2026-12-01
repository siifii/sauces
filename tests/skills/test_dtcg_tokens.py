"""W3C Design Tokens (DTCG) integration: schema, references, report."""
import json
import shutil

from conftest import REPO, run_script

SAMPLE = REPO / "tests/data/sauces_sample"
SCHEMA = REPO / "skills/ingest/references/manifest-schema.json"


def read(rel):
    return (REPO / rel).read_text()


def test_references_describe_dtcg_tokens():
    dtcg = read("skills/ingest/references/dtcg.md")
    for needle in ("parse_dtcg.py", "origin", "dtcg", "never snap", "Figma"):
        assert needle in dtcg, needle
    ingest = read("skills/ingest/SKILL.md")
    assert "dtcg.md" in ingest
    assert ".tokens.json" in ingest


def test_schema_accepts_dtcg_source_and_tokens(tmp_path):
    manifest = json.loads((SAMPLE / "manifest.json").read_text())
    manifest["sources"].append({
        "ref": "designs/design.tokens.json",
        "kind": "dtcg",
        "status": "ok",
    })
    manifest["tokens"] = {
        "colors": [
            {
                "hex": "#3D5AFE",
                "name": "primary",
                "origin": "dtcg",
                "modes": {"dark": "#8C9EFF"},
                "source": {"kind": "dtcg", "name": "color.primary", "alias_of": "color.indigo.500"},
            }
        ],
        "typography": [
            {
                "name": "title",
                "size": 28,
                "weight": 600,
                "line_height": 36,
                "family": "Inter",
                "origin": "dtcg",
                "source": {"kind": "dtcg", "name": "typography.title"},
            }
        ],
        "spacing": [
            {
                "value": 16,
                "name": "md",
                "origin": "dtcg",
                "source": {"kind": "dtcg", "name": "spacing.md"},
            }
        ],
        "radii": [
            {
                "value": 12,
                "name": "card",
                "origin": "dtcg",
                "source": {"kind": "dtcg", "name": "radius.card"},
            }
        ],
    }
    path = tmp_path / "m.json"
    path.write_text(json.dumps(manifest))
    check = run_script("check_json.py", str(SCHEMA), str(path))
    assert check.returncode == 0, check.stdout + check.stderr


def test_report_shows_dtcg_token_provenance(tmp_path):
    d = tmp_path / "s"
    shutil.copytree(SAMPLE, d)
    manifest = json.loads((d / "manifest.json").read_text())
    manifest["tokens"]["colors"] = [
        {
            "hex": "#3D5AFE",
            "name": "primary",
            "origin": "dtcg",
            "source": {"kind": "dtcg", "name": "color.primary"},
        },
        {
            "hex": "#FFFFFF",
            "name": "surface",
            "origin": "extracted",
            "coverage": 0.8,
        },
    ]
    (d / "manifest.json").write_text(json.dumps(manifest))
    out = tmp_path / "r.html"
    result = run_script("report_render.py", "--sauces-dir", str(d), "-o", str(out))
    assert result.returncode == 0, result.stderr
    html = out.read_text()
    assert "color.primary" in html
    assert "1 of 2 colors from design tokens" in html
    assert "1 sampled from pixels" in html
