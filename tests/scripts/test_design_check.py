"""design_check.py: generic-AI design tells, contrast and touch targets in mockup HTML."""
import json

import pytest

from conftest import REPO, run_script

CLEAN = REPO / "tests/data/design_check/clean"


def page(style="", body="<p>Fresh bread</p>"):
    return f"<!doctype html><html><head><style>{style}</style></head><body>{body}</body></html>"


def check(tmp_path, html, *extra, name="a.html"):
    f = tmp_path / name
    f.write_text(html)
    return run_script("design_check.py", *extra, str(f))


def rules(r):
    return [f["rule"] for f in json.loads(r.stdout)["findings"]]


HITS = [
    ("gradient-text", page(".t { background: linear-gradient(#8A4B2A, #2B211A); "
                           "-webkit-background-clip: text; color: transparent; }")),
    ("default-ai-gradient", page(".hero { background: linear-gradient(135deg, #6366f1, #8b5cf6); }")),
    ("colored-glow", page(".card { box-shadow: 0 0 40px #8b5cf6; }")),
    ("glass-overuse", page(".a { backdrop-filter: blur(12px); } .b { backdrop-filter: blur(8px); }")),
    ("emoji-text", page(body="<p>New ✨ menu</p>")),
    ("emoji-text", page(body="<p>Order now 🍞</p>")),
    ("tracked-uppercase", page("".join(
        f".l{i} {{ text-transform: uppercase; letter-spacing: 0.12em; }}" for i in range(4)))),
    ("all-pill", page("button { border-radius: 9999px; } .btn-ghost { border-radius: 999px; }")),
    ("decorative-animation", page(".dot { animation: pulse 2s infinite; }")),
    ("low-contrast", page(":root { --color-text: #C9B8A0; --color-surface: #F6EFE6; }")),
    ("small-target", page("button { min-block-size: 36px; }")),
    ("small-target", page(".btn { height: 36px; }")),
    ("placeholder-text", page(body="<p>Lorem ipsum dolor sit amet</p>")),
]

NEAR_MISSES = [
    page(".hero { background: linear-gradient(#F3E9DC, #EADBC8); }"),
    page(".card { box-shadow: 0 1px 3px rgba(0,0,0,.12); }"),
    page(".sheet { backdrop-filter: blur(12px); }"),
    page(body="<p>© 2026 Crumb &amp; Co.</p><p lang=\"ar\">خبز طازج كل صباح</p>"),
    page("".join(f".l{i} {{ text-transform: uppercase; letter-spacing: 0.12em; }}" for i in range(3))),
    page("button { border-radius: 9999px; } .btn-ghost { border-radius: 8px; }"),
    page(".spinner { animation: spin 1s linear 1; }"),
    page(":root { --color-text: #2B211A; --color-surface: #F6EFE6; }"),
    page("button { min-block-size: 48px; }"),
]


@pytest.mark.parametrize("rule,html", HITS, ids=[f"{r}-{i}" for i, (r, _) in enumerate(HITS)])
def test_hits(tmp_path, rule, html):
    r = check(tmp_path, html)
    assert r.returncode == 1, r.stdout + r.stderr
    assert rule in rules(r), r.stdout


@pytest.mark.parametrize("html", NEAR_MISSES)
def test_near_misses(tmp_path, html):
    r = check(tmp_path, html)
    assert r.returncode == 0, r.stdout + r.stderr
    assert rules(r) == []


def test_low_contrast_names_pair_ratio_and_nearest_passing_shade(tmp_path):
    r = check(tmp_path, page(":root { --color-text: #C9B8A0; --color-surface: #F6EFE6; }"))
    [finding] = json.loads(r.stdout)["findings"]
    assert finding["rule"] == "low-contrast"
    text = finding["text"]
    assert text.startswith("--color-text on --color-surface ")
    assert ":1 < 4.5:1; nearest passing: #" in text
    ratio = float(text.split(" ")[3].split(":")[0])
    assert 1.0 < ratio < 4.5
    shade = text.rsplit("#", 1)[1]
    assert len(shade) == 6
    passing = page(f":root {{ --color-text: #{shade}; --color-surface: #F6EFE6; }}")
    assert check(tmp_path, passing, name="b.html").returncode == 0


def test_low_contrast_skips_absent_tokens(tmp_path):
    r = check(tmp_path, page(":root { --color-text: #C9B8A0; }"))
    assert r.returncode == 0, r.stdout


def test_min_target_flag(tmp_path):
    html = page("button { min-block-size: 44px; }")
    assert check(tmp_path, html).returncode == 0
    assert "small-target" in rules(check(tmp_path, html, "--min-target", "48"))


def test_findings_have_file_line_rule_text(tmp_path):
    r = check(tmp_path, "<!doctype html>\n<html><body>\n<p>Lorem ipsum</p>\n</body></html>\n")
    [f] = json.loads(r.stdout)["findings"]
    assert f["file"].endswith("a.html") and f["line"] == 3 and f["rule"] == "placeholder-text"
    assert "Lorem" in f["text"]


def make_direction(root, name, tokens, body="<main><h1>Good morning</h1><button>Order</button></main>"):
    d = root / name
    d.mkdir()
    (d / "home.html").write_text(page(f":root {{ {tokens} }}", body))
    return d


def test_same_tokens_across_directions(tmp_path):
    a = make_direction(tmp_path, "1-a", "--color-brand: #8A4B2A; --radius-m: 8px;",
                       body="<main><h1>Hi</h1></main>")
    b = make_direction(tmp_path, "2-b", "--color-brand: #8A4B2A; --radius-m: 8px;",
                       body="<section><ul><li>Hi</li></ul></section>")
    r = run_script("design_check.py", "--directions", str(a), str(b))
    assert r.returncode == 1
    assert rules(r) == ["same-tokens"]


def test_same_layout_across_directions(tmp_path):
    a = make_direction(tmp_path, "1-a", "--color-brand: #8A4B2A;")
    b = make_direction(tmp_path, "2-b", "--color-brand: #1F4D3A;")
    r = run_script("design_check.py", "--directions", str(a), str(b))
    assert r.returncode == 1
    assert rules(r) == ["same-layout"]


def test_distinct_directions_pass(tmp_path):
    a = make_direction(tmp_path, "1-a", "--color-brand: #8A4B2A;")
    b = make_direction(tmp_path, "2-b", "--color-brand: #1F4D3A;",
                       body="<header><h1>Hi</h1></header><ul><li><a href='#'>Bread</a></li></ul>")
    r = run_script("design_check.py", "--directions", str(a), str(b))
    assert r.returncode == 0, r.stdout


def test_clean_sample_direction_passes():
    r = run_script("design_check.py", *map(str, sorted(CLEAN.glob("*.html"))))
    assert r.returncode == 0, r.stdout + r.stderr
    assert json.loads(r.stdout)["findings"] == []


def test_usage_errors():
    assert run_script("design_check.py").returncode == 2
    assert run_script("design_check.py", "/no/such/file.html").returncode == 2


def test_help_lists_rules_and_defaults():
    r = run_script("design_check.py", "--help")
    assert r.returncode == 0
    for rule in ("gradient-text", "default-ai-gradient", "colored-glow", "glass-overuse",
                 "emoji-text", "tracked-uppercase", "all-pill", "decorative-animation",
                 "low-contrast", "small-target", "placeholder-text", "same-tokens", "same-layout",
                 "unparsed-token", "physical-direction"):
        assert rule in r.stdout, rule
    assert "44" in r.stdout and "3" in r.stdout


# ------------------------------------------------------------------ final-review fixes

DARK = ("@media (prefers-color-scheme: dark) { :root { --color-surface: #1C1610; "
        "--color-text-variant: #CDBFAF; } }")


def test_dark_media_tokens_do_not_overwrite_light_ones(tmp_path):  # I-1
    light = ":root { --color-text-variant: #6B5A48; --color-surface: #F5ECD9; }"
    r = check(tmp_path, page(light + DARK))
    assert r.returncode == 0, r.stdout


def test_dark_pairs_are_checked_on_their_own(tmp_path):  # I-1
    light = ":root { --color-text: #2B211A; --color-surface: #F5ECD9; }"
    dark = "@media (prefers-color-scheme: dark) { :root { --color-text: #3A3028; --color-surface: #1C1610; } }"
    [f] = json.loads(check(tmp_path, page(light + dark)).stdout)["findings"]
    assert f["rule"] == "low-contrast" and f["text"].startswith("dark: --color-text on --color-surface")


@pytest.mark.parametrize("prefix", ["@import url(x.css);", "@charset \"utf-8\";", "@layer base;"])
def test_statement_at_rules_do_not_hide_tokens(tmp_path, prefix):  # I-2
    r = check(tmp_path, page(prefix + " :root { --color-text: #BBBBBB; --color-surface: #FFFFFF; }"))
    assert "low-contrast" in rules(r), r.stdout


def test_root_in_a_selector_list_counts(tmp_path):  # I-2
    r = check(tmp_path, page(":root, [data-theme=light] { --color-text: #BBBBBB; --color-surface: #FFFFFF; }"))
    assert "low-contrast" in rules(r), r.stdout


def test_hsl_and_alias_tokens_are_resolved(tmp_path):  # I-2, I-3
    css = (":root { --cream: hsl(36, 50%, 94%); --color-surface: var(--cream); "
           "--color-text: #BBBBBB; }")
    assert "low-contrast" in rules(check(tmp_path, page(css)))


def test_unparsable_required_token_is_reported(tmp_path):  # I-2
    css = ":root { --color-text: oklch(0.3 0.02 60); --color-surface: #FFFFFF; }"
    assert rules(check(tmp_path, page(css))) == ["unparsed-token"]


@pytest.mark.parametrize("rule,css", [  # I-3
    ("all-pill", ":root { --radius-pill: 999px; } button { border-radius: var(--radius-pill); } "
                 ".btn-ghost { border-radius: var(--radius-pill); }"),
    ("small-target", ":root { --tap: 36px; } button { min-block-size: var(--tap); }"),
    ("colored-glow", ":root { --color-brand: #8B5CF6; } .card { box-shadow: 0 8px 40px var(--color-brand); }"),
    ("default-ai-gradient", ":root { --a: #6366F1; --b: #8B5CF6; } .hero { background: linear-gradient(var(--a), var(--b)); }"),
])
def test_var_values_are_resolved(tmp_path, rule, css):
    assert rule in rules(check(tmp_path, page(css)))


@pytest.mark.parametrize("css", [  # I-4
    "button svg { height: 20px; }",
    ".btn .icon { height: 16px; }",
    "nav a::after { height: 2px; }",
    ".btn-row { height: 20px; }",
    "input[type=checkbox] { height: 20px; }",
])
def test_small_target_only_on_the_interactive_element(tmp_path, css):
    r = check(tmp_path, page(css))
    assert "small-target" not in rules(r), r.stdout


@pytest.mark.parametrize("css", [  # I-5
    ".spinner { animation: spin 1s linear infinite; }",
    ".loader { animation: spin 1s linear infinite; }",
    "[role=progressbar] { animation: bar 2s infinite; }",
])
def test_loading_indicators_may_loop(tmp_path, css):
    assert "decorative-animation" not in rules(check(tmp_path, page(css)))


def test_accepted_contrast_pair_is_a_note_not_a_failure(tmp_path):  # I-9
    css = ":root { --color-text: #C9B8A0; --color-surface: #F6EFE6; }"
    r = check(tmp_path, page(css), "--accept", "text/surface")
    assert r.returncode == 0, r.stdout
    out = json.loads(r.stdout)
    assert out["findings"] == []
    assert out["accepted"][0]["text"].startswith("--color-text on --color-surface")


def test_accept_rejects_unknown_pairs(tmp_path):
    r = check(tmp_path, page(""), "--accept", "brand/text")
    assert r.returncode == 2


@pytest.mark.parametrize("css", [  # I-8
    ".a { margin-left: 8px; }", ".a { padding-right: 4px; }", ".a { left: 0; }",
    ".a { float: right; }", ".a { text-align: left; }", ".a { border-left: 1px solid; }",
])
def test_physical_direction(tmp_path, css):
    assert "physical-direction" in rules(check(tmp_path, page(css)))


def test_logical_properties_pass(tmp_path):
    css = ".a { margin-inline-start: 8px; padding-inline-end: 4px; inset-inline-start: 0; text-align: start; }"
    assert rules(check(tmp_path, page(css))) == []
