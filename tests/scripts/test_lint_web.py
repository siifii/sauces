import json

import pytest

from conftest import run_script


def lint(tmp_path, rel, code, *extra, platform="web-react"):
    f = tmp_path / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(code)
    return run_script("lint_generated.py", "--platform", platform, *extra, str(f))


def findings(r):
    return json.loads(r.stdout)["findings"]


def rules(r):
    return [(f["line"], f["rule"]) for f in findings(r)]


# ---------------------------------------------------------------- web-react

@pytest.mark.parametrize("rel,code,expected", [
    ("a.tsx", 'const s = {color: "#3D5AFE"};', [(1, "hardcoded-color")]),
    ("a.tsx", "const B = styled.button`\n  background: rgb(61 90 254);\n`;", [(2, "hardcoded-color")]),
    ("a.tsx", '<div className="bg-[#3D5AFE] p-4" />', [(1, "hardcoded-color")]),
    ("a.module.css", ".x { color: #fff; }", [(1, "hardcoded-color")]),
    ("a.css", ".x {\n  color: oklch(0.6 0.2 260);\n}", [(2, "hardcoded-color")]),
    ("a.tsx", "<h1>Welcome back</h1>", [(1, "hardcoded-string")]),
    ("a.tsx", "<p>Hello <b>{name}</b></p>", [(1, "hardcoded-string")]),
    ("a.tsx", '<input aria-label="Email" id="e" />', [(1, "hardcoded-string")]),
    ("a.tsx", '<img src={eye} alt="Show password" />', [(1, "hardcoded-string")]),
    ("a.css", ".x { margin-left: 8px; }", [(1, "physical-direction")]),
    ("a.css", ".x { text-align: right; float: left; }",
     [(1, "physical-direction"), (1, "physical-direction")]),
    ("a.tsx", "const s = {paddingRight: 4};", [(1, "physical-direction")]),
    ("a.tsx", '<div className="ml-2 text-left" />',
     [(1, "physical-direction"), (1, "physical-direction")]),
    ("a.tsx", 'const c = clsx("ml-2", active && "pr-4");',
     [(1, "physical-direction"), (1, "physical-direction")]),
    ("a.tsx", 'const buttonClass = "pl-4 rounded";', [(1, "physical-direction")]),
    ("a.tsx", 'const b = cva("px-4", { variants: { s: { lg: "mr-2" } } });', [(1, "physical-direction")]),
    ("a.tsx", "<div className={`ml-2 ${x}`} />", [(1, "physical-direction")]),
    ("a.tsx", "<img src={logo} />", [(1, "a11y-basic")]),
    ("a.tsx", "<div onClick={go}>{t('k')}</div>", [(1, "a11y-basic")]),
    ("a.tsx", "<input type=\"email\" />", [(1, "a11y-basic")]),
])
def test_web_react_hits(tmp_path, rel, code, expected):
    r = lint(tmp_path, rel, code)
    assert r.returncode == 1, r.stderr
    assert sorted(rules(r)) == sorted(expected)


@pytest.mark.parametrize("rel,code", [
    ("a.css", "#fade { color: var(--brand); }"),
    ("a.css", "a:hover #add {\n  color: currentColor;\n}"),
    ("a.css", ".x { margin-inline-start: 8px; border-color: transparent; }"),
    ("a.tsx", 'const [v, setV] = useState<string>("");'),
    ("a.tsx", "<h1>{t('login.title')}</h1>"),
    ("a.tsx", '<img src={d} alt="" />'),
    ("a.tsx", '<div className="bg-primary ms-2 text-start" />'),
    ("a.tsx", "if (a > b && c < d) go();"),
    ("a.tsx", '<input id="email" />\n<label htmlFor="email">{t("e")}</label>'),
    ("a.tsx", "// <h1>Old title</h1>"),
    ("a.tsx", 'const s = "Swipe left-to-right";'),
    ("a.tsx", 'const label = t("align.text-left");'),
    ("a.tsx", 'const url = "/docs/right-to-left";'),
    ("a.tsx", "<label htmlFor={id}>{label}</label>\n<div>\n<span />\n<input\n  id={id}\n/>"),
])
def test_web_react_near_misses(tmp_path, rel, code):
    r = lint(tmp_path, rel, code)
    assert r.returncode == 0, r.stdout + r.stderr
    assert findings(r) == []


def test_web_react_token_file_allows_colors(tmp_path):
    code = ":root {\n  --brand: #3D5AFE;\n}\n"
    r = lint(tmp_path, "src/theme/tokens.css", code, "--allow-colors", "**/src/theme/**")
    assert r.returncode == 0, r.stdout
    r = lint(tmp_path, "src/theme/tokens.css", code + ".x { margin-left: 1px; }\n",
             "--allow-colors", "**/src/theme/**")
    assert rules(r) == [(4, "physical-direction")]


# ---------------------------------------------------------------- web-html

@pytest.mark.parametrize("rel,code,expected", [
    ("index.html", "<h1>Welcome back</h1>", [(1, "hardcoded-string")]),
    ("index.html", '<input placeholder="Email" data-i18n-attr="aria-label:login.email">',
     [(1, "hardcoded-string"), (1, "a11y-basic")]),
    ("index.html", '<p style="color: red">{x}</p>', [(1, "inline-style")]),
    ("index.html", "<main>\n<section>\n<h1 data-i18n=\"t\">Hi</h1>\n</main>", [(2, "html-parse")]),
    ("index.html", '<img src="logo.svg">', [(1, "a11y-basic")]),
    ("index.html", '<div onclick="go()" data-i18n="k">Go</div>', [(1, "a11y-basic")]),
    ("css/site.css", ".x { padding-right: 2px; color: #B3261E; }",
     [(1, "hardcoded-color"), (1, "physical-direction")]),
    ("components/x-card/x-card.js", "this.innerHTML = `\n  <h2>Card title</h2>`;",
     [(2, "hardcoded-string")]),
    ("components/x-card/x-card.js", "el.style.color = '#fff';", [(1, "hardcoded-color")]),
])
def test_web_html_hits(tmp_path, rel, code, expected):
    r = lint(tmp_path, rel, code, platform="web-html")
    assert r.returncode == 1, r.stderr
    assert sorted(rules(r)) == sorted(expected)


@pytest.mark.parametrize("rel,code", [
    ("index.html", '<h1 data-i18n="login.title">Welcome back</h1>'),
    ("index.html", '<p data-i18n="k">Hi <b>there</b></p>'),
    ("index.html", '<input id="e" placeholder="Email" data-i18n-attr="placeholder:login.email">\n'
                   '<label for="e" data-i18n="login.email">Email</label>'),
    ("index.html", '<label data-i18n="l">Email <input type="email"></label>'),
    ("index.html", "<ul><li data-i18n=\"a\">A<li data-i18n=\"b\">B</ul>"),
    ("index.html", "<p>&nbsp;&copy; 2026</p>"),
    ("index.html", "<script>const s = 'Sign in';</script><style>.x{color:var(--c)}</style>"),
    ("index.html", "<!-- <h1>Old</h1> -->"),
    ("page.njk", "<h1>{{ t('login.title') }}</h1>"),
    ("Card.astro", "---\nconst { title } = Astro.props;\n---\n<h2>{title}</h2>"),
    ("index.html", '<img src="d.svg" alt="">'),
])
def test_web_html_near_misses(tmp_path, rel, code):
    r = lint(tmp_path, rel, code, platform="web-html")
    assert r.returncode == 0, r.stdout + r.stderr
    assert findings(r) == []


def test_web_html_ignore_marker(tmp_path):
    r = lint(tmp_path, "index.html", "<h1>Brand</h1> <!-- sauces-lint-ignore -->",
             platform="web-html")
    assert r.returncode == 0, r.stdout


def test_web_html_js_template_line_offset(tmp_path):
    code = "const a = 1;\nconst b = 2;\nel.innerHTML = `<h2>Card title</h2>`;\n"
    r = lint(tmp_path, "x.js", code, platform="web-html")
    assert rules(r) == [(3, "hardcoded-string")]


# ----------------------------------------------------------------- web-vue

VUE_HITS = [
    ("hardcoded-color style block", "<template><p class='a'>{{ t('x') }}</p></template>\n<style scoped>\n.a { color: #3D5AFE; }\n</style>\n", "hardcoded-color"),
    ("hardcoded-color :style", "<template><p :style=\"{ color: '#3D5AFE' }\">{{ t('x') }}</p></template>\n", "hardcoded-color"),
    ("tailwind arbitrary color", "<template><p class=\"bg-[#3D5AFE]\">{{ t('x') }}</p></template>\n", "hardcoded-color"),
    ("literal text", "<template><h1>Sign in</h1></template>\n", "hardcoded-string"),
    ("literal aria-label", "<template><button aria-label=\"Close\">{{ t('x') }}</button></template>\n", "hardcoded-string"),
    ("physical css", "<template><p>{{ t('x') }}</p></template>\n<style scoped>\n.a { margin-left: 8px; }\n</style>\n", "physical-direction"),
    ("tailwind physical", "<template><p class=\"ml-2\">{{ t('x') }}</p></template>\n", "physical-direction"),
    ("img no alt", "<template><img src=\"a.png\"></template>\n", "a11y-basic"),
    ("click on div", "<template><div @click=\"go\">{{ t('x') }}</div></template>\n", "a11y-basic"),
    ("unlabelled input", "<template><input type=\"text\"></template>\n", "a11y-basic"),
    ("bound label mismatch", "<template><label :for=\"a\">{{ t('x') }}</label><input :id=\"b\"></template>\n", "a11y-basic"),
    ("bound for vs literal id", "<template><label :for=\"e\">{{ t('x') }}</label><input id=\"e\"></template>\n", "a11y-basic"),
]
VUE_NEAR_MISSES = [
    "<template><h1>{{ t('login.title') }}</h1></template>\n",
    "<template><h1 :title=\"t('a')\">{{ $t('a') }}</h1></template>\n",
    "<template><label for=\"e\">{{ t('a') }}</label><input id=\"e\" type=\"text\"></template>\n",
    "<template><button @click=\"go\">{{ t('a') }}</button></template>\n<style scoped>\n.a { color: var(--c); margin-inline-start: 8px; }\n</style>\n",
    "<template><img src=\"a.png\" alt=\"\"></template>\n",
    "<template><label :for=\"inputId\">{{ label }}</label><input :id=\"inputId\" v-model=\"m\"></template>\n",
    "<template><label v-bind:for=\"inputId\">{{ label }}</label><input v-bind:id=\"inputId\"></template>\n",
    "<template><input :aria-label=\"t('a')\" type=\"search\"></template>\n",
]


VUE_HIT_LINES = {
    "hardcoded-color style block": 3,
    "hardcoded-color :style": 1,
    "tailwind arbitrary color": 1,
    "literal text": 1,
    "literal aria-label": 1,
    "physical css": 3,
    "tailwind physical": 1,
    "img no alt": 1,
    "click on div": 1,
    "unlabelled input": 1,
    "bound label mismatch": 1,
    "bound for vs literal id": 1,
}


@pytest.mark.parametrize("name,code,rule", VUE_HITS, ids=[n for n, _, _ in VUE_HITS])
def test_vue_hits(tmp_path, name, code, rule):
    r = lint(tmp_path, "a.vue", code, platform="web-vue")
    assert r.returncode == 1, r.stdout + r.stderr
    hits = rules(r)
    assert (VUE_HIT_LINES[name], rule) in hits, hits


@pytest.mark.parametrize("code", VUE_NEAR_MISSES)
def test_vue_near_misses(tmp_path, code):
    r = lint(tmp_path, "a.vue", code, platform="web-vue")
    assert r.returncode == 0, r.stdout + r.stderr
    assert findings(r) == []


def test_vue_token_file_allows_colors(tmp_path):
    code = ":root {\n  --brand: #3D5AFE;\n}\n"
    r = lint(tmp_path, "src/theme/tokens.css", code, "--allow-colors", "**/src/theme/**",
             platform="web-vue")
    assert r.returncode == 0, r.stdout
    r = lint(tmp_path, "src/theme/tokens.css", code + ".x { margin-left: 1px; }\n",
             "--allow-colors", "**/src/theme/**", platform="web-vue")
    assert rules(r) == [(4, "physical-direction")]


def test_vue_script_setup_color_hit_and_ts_string_near_miss(tmp_path):
    code = "<script setup lang=\"ts\">\nconst c = '#fff';\n</script>\n"
    r = lint(tmp_path, "a.vue", code, platform="web-vue")
    assert rules(r) == [(2, "hardcoded-color")]
    r = lint(tmp_path, "b.ts", "export const testId = 'login-button';\n", platform="web-vue")
    assert r.returncode == 0, r.stdout
    assert findings(r) == []


def test_vue_inline_style_not_a_finding(tmp_path):
    code = ("<template><div style=\"margin-left:4px;color:#abcdef\">{{ t('x') }}</div>"
            "</template>\n")
    r = lint(tmp_path, "a.vue", code, platform="web-vue")
    assert sorted(rules(r)) == [(1, "hardcoded-color"), (1, "physical-direction")]


def test_vue_v_bind_class_and_style(tmp_path):
    code = "<template><p v-bind:class=\"'ml-2'\">{{ t('x') }}</p></template>\n"
    r = lint(tmp_path, "a.vue", code, platform="web-vue")
    assert rules(r) == [(1, "physical-direction")]
    code = "<template><p v-bind:style=\"{ color: '#3D5AFE' }\">{{ t('x') }}</p></template>\n"
    r = lint(tmp_path, "a.vue", code, platform="web-vue")
    assert rules(r) == [(1, "hardcoded-color")]


# ------------------------------------------------------------- web-svelte

def svelte(tmp_path, code, rel="a.svelte", *extra):
    return lint(tmp_path, rel, code, *extra, platform="web-svelte")


def test_svelte_script_color_hit_and_ts_string_near_miss(tmp_path):
    r = svelte(tmp_path, "<script lang=\"ts\">\n  const c = '#fff';\n</script>\n")
    assert rules(r) == [(2, "hardcoded-color")]
    r = svelte(tmp_path, "export const testId = 'login-button';\n", "b.svelte.ts")
    assert r.returncode == 0, r.stdout
    assert findings(r) == []
    r = svelte(tmp_path, "export const c = '#fff';\n", "c.svelte.js")
    assert rules(r) == [(1, "hardcoded-color")]


def test_svelte_style_blocks_and_token_file(tmp_path):
    code = "<p>{m.x()}</p>\n<style>\n  p { color: #fff; margin-left: 1px; }\n</style>\n"
    assert sorted(rules(svelte(tmp_path, code))) == [(3, "hardcoded-color"), (3, "physical-direction")]
    code = "<p>{m.x()}</p>\n<style lang=\"scss\">\n  $a: 1px;\n  p { padding-right: $a; }\n</style>\n"
    assert rules(svelte(tmp_path, code)) == [(4, "physical-direction")]
    css = ":root {\n  --brand: #3D5AFE;\n}\n"
    r = svelte(tmp_path, css, "src/theme/tokens.css", "--allow-colors", "**/src/theme/**")
    assert r.returncode == 0, r.stdout


def test_svelte_template_strings(tmp_path):
    r = svelte(tmp_path, "<script>\n  let a = 1;\n</script>\n\n<h1>Welcome back</h1>\n")
    assert rules(r) == [(5, "hardcoded-string")]


@pytest.mark.parametrize("code", [
    "<h1>{m.welcome()}</h1>\n",
    "<h1>{$t('welcome')}</h1>\n",
    "{#if cond}\n  <p>{m.a()}</p>\n{:else}\n  <p>{m.b()}</p>\n{/if}\n",
    "{#if user &&\n  user.name === 'Bob'}\n  <p>{m.a()}</p>\n{:else if other}\n  <p>{m.b()}</p>\n{/if}\n",
    "{#each items as item (item.id)}\n  <li>{item.name}</li>\n{/each}\n",
    "{#snippet row(item)}\n  <li>{item}</li>\n{/snippet}\n{@render row('x')}\n",
    "{@render children?.()}\n",
    "<script>\n  let { id } = $props();\n</script>\n<label for={id}>{m.email()}</label>\n<input {id} />\n",
])
def test_svelte_template_near_misses(tmp_path, code):
    r = svelte(tmp_path, code)
    assert r.returncode == 0, r.stdout + r.stderr
    assert findings(r) == []


@pytest.mark.parametrize("code,expected", [
    ("<div onclick={go}>{m.a()}</div>\n", [(1, "a11y-basic")]),
    ("<span on:click={go}>{m.a()}</span>\n", [(1, "a11y-basic")]),
    ("<img src=\"a.png\" />\n", [(1, "a11y-basic")]),
    ("<input type=\"text\" />\n", [(1, "a11y-basic")]),
    ("<label for=\"a\">{m.a()}</label>\n<input id={id} />\n", [(2, "a11y-basic")]),
])
def test_svelte_a11y_hits(tmp_path, code, expected):
    assert rules(svelte(tmp_path, code)) == expected


@pytest.mark.parametrize("code", [
    "<img src=\"a.png\" alt={m.logo()} />\n",
    "<input type=\"text\" aria-label={m.email()} />\n",
    "<input aria-labelledby={lid} />\n",
    "<label for={id}>{m.a()}</label>\n<input id={id} />\n",
    "<button title={m.t()} onclick={go}>{m.a()}</button>\n",
    "<input placeholder={m.p()} aria-label={m.p()} />\n",
])
def test_svelte_a11y_near_misses(tmp_path, code):
    r = svelte(tmp_path, code)
    assert r.returncode == 0, r.stdout + r.stderr


def test_svelte_class_and_style_attributes(tmp_path):
    code = "<p class=\"ml-4 bg-[#3D5AFE]\">{m.a()}</p>\n"
    assert sorted(rules(svelte(tmp_path, code))) == [(1, "hardcoded-color"), (1, "physical-direction")]
    code = "<p class={active ? 'pr-2' : ''}>{m.a()}</p>\n"
    assert rules(svelte(tmp_path, code)) == [(1, "physical-direction")]
    code = "<p class:text-left={on}>{m.a()}</p>\n"
    assert rules(svelte(tmp_path, code)) == [(1, "physical-direction")]
    code = "<p style=\"margin-left:4px;color:#abcdef\">{m.a()}</p>\n"
    assert sorted(rules(svelte(tmp_path, code))) == [(1, "hardcoded-color"), (1, "physical-direction")]
    code = "<p style:color={'#3D5AFE'}>{m.a()}</p>\n"
    assert rules(svelte(tmp_path, code)) == [(1, "hardcoded-color")]
    code = "<p style={`color: #3D5AFE`}>{m.a()}</p>\n"
    assert rules(svelte(tmp_path, code)) == [(1, "hardcoded-color")]
    code = "<p style:color={theme.fg}>{m.a()}</p>\n"
    assert findings(svelte(tmp_path, code)) == []


def test_svelte_ignore_markers(tmp_path):
    r = svelte(tmp_path, "<h1>Welcome</h1> <!-- sauces-lint-ignore -->\n<h2>Bye</h2>\n")
    assert rules(r) == [(2, "hardcoded-string")]
    r = svelte(tmp_path, "<script>\n  const c = '#fff'; // sauces-lint-ignore\n</script>\n")
    assert r.returncode == 0, r.stdout
