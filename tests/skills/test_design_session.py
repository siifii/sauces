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
