"""Tests for scripts/parse_dtcg.py (W3C Design Tokens / DTCG parser)."""
import json

from conftest import run_script


def parse(tmp_path, *files):
    paths = []
    for name, data in files:
        p = tmp_path / name
        p.write_text(data if isinstance(data, str) else json.dumps(data))
        paths.append(str(p))
    return run_script("parse_dtcg.py", *paths)


def test_parses_colors_aliases_and_dark_mode(tmp_path):
    tokens = {
        "color": {
            "$type": "color",
            "primitive": {
                "indigo500": {"$value": "#3D5AFE"},
                "indigo300": {"$value": "#8C9EFF"},
                "white": {"$value": "#fff"},
            },
            "primary": {
                "$value": "{color.primitive.indigo500}",
                "$extensions": {"mode": {"dark": "{color.primitive.indigo300}"}},
            },
            "surface": {
                "$value": {"colorSpace": "srgb", "components": [1.0, 1.0, 1.0]},
                "$extensions": {"com.figma.modes": {"dark": "#121212"}},
            },
        }
    }
    res = parse(tmp_path, ("design.tokens.json", tokens))
    assert res.returncode == 0, res.stderr
    out = json.loads(res.stdout)
    by_src = {c["source"]["name"]: c for c in out["tokens"]["colors"]}

    primary = by_src["color.primary"]
    assert primary["hex"] == "#3D5AFE"
    assert primary["name"] == "primary"
    assert primary["origin"] == "dtcg"
    assert primary["source"] == {
        "kind": "dtcg",
        "name": "color.primary",
        "alias_of": "color.primitive.indigo500",
    }
    assert primary["modes"] == {"dark": "#8C9EFF"}

    surface = by_src["color.surface"]
    assert surface["hex"] == "#FFFFFF"
    assert surface["modes"] == {"dark": "#121212"}

    assert by_src["color.primitive.white"]["hex"] == "#FFFFFF"


def test_parses_dimensions_spacing_and_radii(tmp_path):
    tokens = {
        "spacing": {
            "$type": "dimension",
            "sm": {"$value": "8px"},
            "md": {"$value": "1rem"},
            "lg": {"$value": {"value": 24, "unit": "px"}},
        },
        "radius": {
            "$type": "dimension",
            "card": {"$value": "12px"},
            "pill": {"$value": {"value": 999, "unit": "px"}},
        },
    }
    res = parse(tmp_path, ("dims.tokens.json", tokens))
    assert res.returncode == 0, res.stderr
    out = json.loads(res.stdout)["tokens"]

    spacing = {s["name"]: s for s in out["spacing"]}
    assert spacing["sm"]["value"] == 8
    assert spacing["md"]["value"] == 16
    assert spacing["lg"]["value"] == 24
    assert spacing["sm"]["origin"] == "dtcg"
    assert spacing["sm"]["source"] == {"kind": "dtcg", "name": "spacing.sm"}

    radii = {r["name"]: r for r in out["radii"]}
    assert radii["card"]["value"] == 12
    assert radii["pill"]["value"] == 999
    assert radii["card"]["source"] == {"kind": "dtcg", "name": "radius.card"}


def test_parses_typography_composites(tmp_path):
    tokens = {
        "font": {
            "sans": {"$type": "fontFamily", "$value": ["Inter", "system-ui"]},
        },
        "typography": {
            "$type": "typography",
            "title": {
                "$value": {
                    "fontFamily": "{font.sans}",
                    "fontSize": "28px",
                    "fontWeight": "semibold",
                    "lineHeight": "36px",
                }
            },
            "body": {
                "$value": {
                    "fontFamily": "Inter",
                    "fontSize": "1rem",
                    "fontWeight": 400,
                    "lineHeight": 1.5,
                }
            },
        },
    }
    res = parse(tmp_path, ("type.tokens.json", tokens))
    assert res.returncode == 0, res.stderr
    out = json.loads(res.stdout)["tokens"]["typography"]
    by_name = {t["name"]: t for t in out}

    assert by_name["title"] == {
        "name": "title",
        "family": "Inter",
        "size": 28,
        "weight": 600,
        "line_height": 36,
        "origin": "dtcg",
        "source": {"kind": "dtcg", "name": "typography.title"},
    }
    assert by_name["body"] == {
        "name": "body",
        "family": "Inter",
        "size": 16,
        "weight": 400,
        "line_height": 24,
        "origin": "dtcg",
        "source": {"kind": "dtcg", "name": "typography.body"},
    }


def test_detects_alias_cycles_without_crashing(tmp_path):
    tokens = {
        "color": {
            "$type": "color",
            "a": {"$value": "{color.b}"},
            "b": {"$value": "{color.a}"},
        }
    }
    res = parse(tmp_path, ("cycle.tokens.json", tokens))
    assert res.returncode == 0, res.stderr
    out = json.loads(res.stdout)
    assert out["tokens"]["colors"] == []
    assert any("cycle" in w.lower() for w in out["warnings"])


def test_merges_multiple_files_later_wins(tmp_path):
    base = {"color": {"$type": "color", "primary": {"$value": "#111111"}}}
    override = {"color": {"$type": "color", "primary": {"$value": "#3D5AFE"}}}
    res = parse(tmp_path, ("base.tokens.json", base), ("brand.tokens.json", override))
    assert res.returncode == 0, res.stderr
    colors = json.loads(res.stdout)["tokens"]["colors"]
    assert len(colors) == 1
    assert colors[0]["hex"] == "#3D5AFE"


def test_invalid_json_exits_1_and_missing_file_exits_2(tmp_path):
    bad = parse(tmp_path, ("broken.tokens.json", "{not json"))
    assert bad.returncode == 1
    missing = run_script("parse_dtcg.py", str(tmp_path / "nope.tokens.json"))
    assert missing.returncode == 2
