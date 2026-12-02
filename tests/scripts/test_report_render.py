import json
import os
import re
import shutil

import pytest

from conftest import REPO, run_script

SAMPLE = REPO / "tests" / "data" / "sauces_sample"
SECTIONS = ("summary", "fidelity", "design-system", "graph", "localization", "audit", "files", "todos",
            "practices", "recommendations")


def render(sauces_dir, tmp_path):
    out = tmp_path / "report.html"
    result = run_script("report_render.py", "--sauces-dir", str(sauces_dir), "-o", str(out))
    assert result.returncode == 0, result.stdout + result.stderr
    return out.read_text()


def section(html, sid):
    m = re.search(rf'<section[^>]*\bid="{sid}"[^>]*>(.*?)</section>', html, re.S)
    assert m, sid
    return m.group(1)


@pytest.fixture(scope="module")
def sample_html(tmp_path_factory):
    return render(SAMPLE, tmp_path_factory.mktemp("report"))


def test_render_sections(sample_html):
    for sid in SECTIONS:
        section(sample_html, sid)
    summary = section(sample_html, "summary")
    assert "93.1" in summary  # login--default's final score
    assert "data:image/png;base64," in section(sample_html, "fidelity")


def test_audit_section_lists_suggestions(sample_html):
    audit = section(sample_html, "audit")
    plan = json.loads((SAMPLE / "plan.json").read_text())
    for sug in plan["design_suggestions"]:
        assert sug["title"] in audit, sug["id"]
        assert sug["guideline"] in audit, sug["id"]
    assert re.search(r"Grow the Forgot password\? hit area.*?\bapply\b", audit, re.S)
    assert re.search(r"Merge #3E5BFE into the brand color.*?\bkeep\b", audit, re.S)
    assert "#3E5BFE" in audit and "0.73" in audit  # measured near-duplicate from design-audit.json


def card_value(html, label):
    m = re.search(r'<div class="num">([^<]*)</div><div class="label">' + re.escape(label) + "</div>", html)
    assert m, label
    return m.group(1)


def test_localization_counts(sample_html):
    loc = section(sample_html, "localization")
    assert card_value(loc, "keys added") == "5"
    assert card_value(loc, "keys reused") == "1"
    assert "Forgot password? stays right-aligned" in loc


def test_self_contained(sample_html):
    assert not re.search(r"<link[^>]+rel=[\"']?stylesheet", sample_html, re.I)
    assert "graph LR" in section(sample_html, "graph")  # <pre> text fallback with the source


def test_default_output_makes_no_network_requests(sample_html):
    assert not re.search(r"<script[^>]+\bsrc=", sample_html, re.I)
    assert not re.search(r"""\b(?:src|href)=["']https?://""", sample_html)
    assert "cdn.jsdelivr" not in sample_html
    assert "<svg" in section(sample_html, "graph")  # inline SVG graph, no script needed


def test_graph_svg_is_honest(sample_html):
    graph = section(sample_html, "graph")
    assert "AppTextField (extend, reuse)" in graph  # both decisions, one node
    assert graph.count("AppTextField (") == 2  # the SVG label and the <pre> source (one node each)
    assert "brand" in graph
    assert "-.->" not in graph  # no invented component-to-token edges


def test_allow_cdn_pins_version_with_sri(tmp_path):
    out = tmp_path / "report.html"
    r = run_script("report_render.py", "--sauces-dir", str(SAMPLE), "-o", str(out), "--allow-cdn")
    assert r.returncode == 0, r.stderr
    html = out.read_text()
    tags = re.findall(r"<script[^>]+\bsrc=[^>]*>", html)
    assert len(tags) == 1, tags
    assert re.search(r"mermaid@\d+\.\d+\.\d+/", tags[0]), tags[0]
    assert re.search(r'integrity="sha384-[A-Za-z0-9+/=]+"', tags[0]) and "crossorigin" in tags[0]


def test_files_section_lists_generated_and_changed(sample_html):
    files = section(sample_html, "files")
    assert "lib/features/login/view/login_page.dart" in files
    assert "lib/l10n/app_ar.arb" in files
    assert re.search(r"login_page\.dart</code>.*?new", files, re.S)
    assert re.search(r"app_ar\.arb</code>.*?changed", files, re.S)


def test_files_section_without_state_says_not_run(tmp_path):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    (sauces / "state.json").unlink()
    assert "not run" in section(render(sauces, tmp_path), "files")


def practice_li(html, needle):
    m = re.search(r"<li[^>]*>(?:(?!</li>).)*" + re.escape(needle) + r"(?:(?!</li>).)*</li>",
                  section(html, "practices"), re.S)
    assert m, needle
    return m.group(0)


def test_practice_contradicted_by_rtl_issue_is_not_ticked(sample_html):
    li = practice_li(sample_html, "Directional layout")
    assert "✓" not in li
    assert "Localization" in li  # points at the evidence


def test_practices_without_evidence_say_not_checked(sample_html):
    for needle in ("Colors and type come from the theme", "Existing components are extended"):
        li = practice_li(sample_html, needle)
        assert "not checked" in li and "✓" not in li, needle


def test_practices_ticked_only_with_evidence(tmp_path):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    (sauces / "lint.json").write_text(json.dumps({"version": 1, "findings": []}))
    html = render(sauces, tmp_path)
    assert "✓" in practice_li(html, "Colors and type come from the theme")
    (sauces / "lint.json").write_text(json.dumps({"version": 1, "findings": [
        {"file": "lib/a.dart", "line": 3, "rule": "hardcoded-color", "text": "Colors.red"}]}))
    html = render(sauces, tmp_path)
    li = practice_li(html, "Colors and type come from the theme")
    assert "✓" not in li and "lib/a.dart" in li


def test_rtl_practice_ticked_when_verify_clean(tmp_path):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    summ = json.loads((sauces / "verify" / "summary.json").read_text())
    for r in summ["results"]:
        r["rtl_issues"] = []
    (sauces / "verify" / "summary.json").write_text(json.dumps(summ))
    assert "✓" in practice_li(render(sauces, tmp_path), "Directional layout")


def test_rtl_screenshot_shown(sample_html):
    assert 'alt="RTL"' in section(sample_html, "fidelity")


def test_summary_counts_distinct_components(sample_html):
    summary = section(sample_html, "summary")
    assert card_value(summary, "components reused") == "0"
    assert card_value(summary, "components extended") == "2"  # AppTextField counted once
    assert card_value(summary, "new components") == "1"
    assert card_value(summary, "reuse rate") == "67%"


def test_assets_card_counts_assets_that_landed_in_project(sample_html):
    loc = section(sample_html, "localization")
    assert card_value(loc, "assets created") == "1"
    assert "assets/icons/eye.svg" in loc


def test_missing_inputs(tmp_path):
    sauces = tmp_path / ".sauces"
    sauces.mkdir()
    shutil.copy(SAMPLE / "manifest.json", sauces / "manifest.json")
    html = render(sauces, tmp_path)
    for sid in SECTIONS:
        body = section(html, sid)
        if sid == "summary":
            assert "not run:" not in body and "screens built" in body
        elif sid == "audit":
            assert "not run" in body and "Palette" in body  # palette comes from the manifest
        else:
            assert "not run" in body, sid


def test_unreadable_json_shows_callout(tmp_path):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    (sauces / "todos.json").write_text("{not json")
    html = render(sauces, tmp_path)
    assert "Unreadable inputs" in section(html, "summary") and "todos.json" in section(html, "summary")


@pytest.mark.parametrize("name", ["plan.json", "project-profile.json", "state.json", "verify/summary.json"])
def test_wrong_shape_json_does_not_crash(tmp_path, name):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    (sauces / name).write_text("[1]")
    html = render(sauces, tmp_path)
    assert "Unreadable inputs" in html and name in html


def test_projects_with_non_dict_entries_do_not_crash(tmp_path):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    prof = json.loads((sauces / "project-profile.json").read_text())
    prof["projects"] = ["x"]
    (sauces / "project-profile.json").write_text(json.dumps(prof))
    render(sauces, tmp_path)


def test_gitignore_step_only_when_missing(tmp_path):
    sauces = tmp_path / "proj" / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    assert ".gitignore" in section(render(sauces, tmp_path), "practices")
    (tmp_path / "proj" / ".gitignore").write_text(".sauces/verify/\n")
    assert ".gitignore" not in section(render(sauces, tmp_path), "practices")


def test_script_is_executable():
    assert os.access(REPO / "scripts" / "report_render.py", os.X_OK)


def test_escapes_design_text(tmp_path):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    plan = json.loads((sauces / "plan.json").read_text())
    plan["design_suggestions"][0]["title"] = '<img src=x onerror="alert(1)">'
    (sauces / "plan.json").write_text(json.dumps(plan))
    html = render(sauces, tmp_path)
    assert "<img src=x" not in html
    assert "&lt;img src=x" in html


def test_default_output_path(tmp_path):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    result = run_script("report_render.py", "--sauces-dir", str(sauces))
    assert result.returncode == 0, result.stderr
    assert (sauces / "report.html").is_file()


def test_missing_sauces_dir_is_usage_error(tmp_path):
    result = run_script("report_render.py", "--sauces-dir", str(tmp_path / "nope"))
    assert result.returncode == 2


def test_report_uses_selected_root_when_projects_share_a_platform(tmp_path):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    profile_path = sauces / "project-profile.json"
    profile = json.loads(profile_path.read_text())
    app = profile["projects"][0]
    profile["projects"] = [
        dict(app, root="first-app", architecture="first-app-architecture"),
        dict(app, root="selected-app", architecture="selected-app-architecture"),
    ]
    profile_path.write_text(json.dumps(profile))

    plan_path = sauces / "plan.json"
    plan = json.loads(plan_path.read_text())
    plan["project_root"] = "selected-app"
    plan_path.write_text(json.dumps(plan))

    html = render(sauces, tmp_path)
    assert "selected-app-architecture" in html
    assert "first-app-architecture" not in html


def test_fidelity_shows_web_breakpoint_states(tmp_path):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    summary_path = sauces / "verify" / "summary.json"
    summary = json.loads(summary_path.read_text())
    for r in summary["results"]:
        old = sauces / "verify" / r["id"]
        r["id"] = r["id"].replace("login--", "login@1440--")
        if old.is_dir():
            old.rename(sauces / "verify" / r["id"])
    summary_path.write_text(json.dumps(summary))
    fidelity = section(render(sauces, tmp_path), "fidelity")
    assert "login@1440--default" in fidelity
    assert "Not rendered" not in fidelity
    assert "data:image/png;base64," in fidelity


def test_fidelity_lists_breakpoints_for_web(tmp_path):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    manifest = json.loads((sauces / "manifest.json").read_text())
    base = manifest["screens"][0]
    manifest["screens"] = [dict(base, id=f"login@{w}", base="login", breakpoint=w) for w in (390, 1440)]
    (sauces / "manifest.json").write_text(json.dumps(manifest))
    plan = json.loads((sauces / "plan.json").read_text())
    plan["platform"] = "web-react"
    plan["breakpoints"] = [{"name": "sm", "min_width": 0, "source": "design"},
                           {"name": "md", "min_width": 768, "source": "project"},
                           {"name": "xl", "min_width": 1440, "source": "design"}]
    (sauces / "plan.json").write_text(json.dumps(plan))
    summary_path = sauces / "verify" / "summary.json"
    summary = json.loads(summary_path.read_text())
    summary["platform"] = "web-react"
    out = []
    for w, score in ((390, 97.5), (1440, 99.3)):
        for r in summary["results"]:
            out.append(dict(r, id=r["id"].replace("login--", f"login@{w}--"), screen=f"login@{w}",
                            score=score if r["state"] == "default" else r["score"]))
    summary["results"] = out
    summary_path.write_text(json.dumps(summary))
    fidelity = section(render(sauces, tmp_path), "fidelity")
    assert "Breakpoints" in fidelity
    assert "97.5" in fidelity and "99.3" in fidelity
    assert "768" in fidelity and "not designed, not verified" in fidelity


def test_fidelity_has_no_breakpoints_block_on_mobile(sample_html):
    assert "Breakpoints" not in section(sample_html, "fidelity")


def test_localization_shows_ltr_rtl_and_pseudo_side_by_side(tmp_path):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    summary_path = sauces / "verify" / "summary.json"
    summary = json.loads(summary_path.read_text())
    png = (REPO / "examples/designs/login/login--default.png").read_bytes()
    default = next(r for r in summary["results"] if r["state"] == "default")
    (sauces / "verify" / default["id"] / "rtl.png").write_bytes(png)
    (sauces / "verify" / default["id"] / "pseudo.png").write_bytes(png)
    default["pseudo_issues"] = ["'Forgot password?' shows without brackets: hard-coded"]
    summary_path.write_text(json.dumps(summary))
    loc = section(render(sauces, tmp_path), "localization")
    assert "Left-to-right" in loc and "Right-to-left" in loc and "Pseudo-locale" in loc
    assert loc.count("data:image/png;base64,") >= 3
    assert "hard-coded" in loc


def test_summary_schema_accepts_pseudo_issues(tmp_path):
    summary = json.loads((SAMPLE / "verify/summary.json").read_text())
    summary["results"][0]["pseudo_issues"] = ["clipped"]
    path = tmp_path / "s.json"
    path.write_text(json.dumps(summary))
    r = run_script("check_json.py", str(REPO / "skills/verify/references/summary-schema.json"), str(path))
    assert r.returncode == 0, r.stdout


def test_lite_run_says_what_was_skipped(tmp_path):
    sauces = tmp_path / ".sauces"
    shutil.copytree(SAMPLE, sauces)
    summary_path = sauces / "verify" / "summary.json"
    summary = json.loads(summary_path.read_text())
    summary["lite"] = True
    summary_path.write_text(json.dumps(summary))
    html = render(sauces, tmp_path)
    assert "Lite run" in section(html, "fidelity")
    r = run_script("check_json.py", str(REPO / "skills/verify/references/summary-schema.json"), str(summary_path))
    assert r.returncode == 0, r.stdout


def test_full_run_has_no_lite_note(sample_html):
    assert "Lite run" not in sample_html


# ---------- compare view ----------

def viewer(html, state):
    m = re.search(rf'<article class="cmp" data-state="{re.escape(state)}".*?</article>', html, re.S)
    assert m, state
    return m.group(0)


def edit_json(path, fn):
    data = json.loads(path.read_text())
    data = fn(data) or data
    path.write_text(json.dumps(data))


def sample_copy(tmp_path):
    dst = tmp_path / "s"
    shutil.copytree(SAMPLE, dst)
    return dst


def test_compare_section_follows_summary(sample_html):
    assert sample_html.index('id="summary"') < sample_html.index('id="compare"') < sample_html.index('id="fidelity"')
    assert 'href="#compare"' in sample_html


def test_compare_viewer_per_rendered_state(sample_html):
    cmp_html = section(sample_html, "compare")
    summary = json.loads((SAMPLE / "verify" / "summary.json").read_text())
    rendered = [r for r in summary["results"] if r["rendered"]]
    assert cmp_html.count('<article class="cmp"') == len(rendered) == 3
    for r in rendered:
        art = viewer(sample_html, r["id"])
        for mode in ("slide", "fade", "blink", "diff"):
            assert f'data-mode="{mode}"' in art
        assert 'data-mode="slide" aria-pressed="true"' in art
        assert art.count('class="cmp-design"') == 1
        assert 'class="cmp-pos"' in art and 'class="cmp-markers-toggle" checked' in art


def test_compare_rounds_and_default_round(sample_html):
    art = viewer(sample_html, "login--default")       # 2 iterations in the sample
    assert 'data-rounds="2"' in art and 'class="cmp-round" min="1" max="2" value="2"' in art
    panels = re.findall(r'<div class="cmp-round-panel" data-round="(\d)"( hidden)? data-score="([\d.]+)"', art)
    assert panels == [("1", " hidden", "88.4"), ("2", "", "93.1")]
    # each round carries its own verdict against the threshold (90): round 1 did not pass
    assert re.findall(r'data-score="[\d.]+" data-verdict="([^"]+)"', art) == ["below threshold", "passed"]
    notes = re.findall(r'<ul class="cmp-notes" data-round="(\d)"( hidden)?>', art)
    assert notes == [("1", " hidden"), ("2", "")]
    assert art.count('class="cmp-built"') == 2 and art.count('class="cmp-diff"') == 2


def test_compare_single_round_has_no_round_slider(sample_html):
    art = viewer(sample_html, "login--error")
    assert 'data-rounds="1"' in art and 'class="cmp-round"' not in art


def test_compare_markers_and_notes(sample_html):
    art = viewer(sample_html, "login--default")
    # region 1 of round 1 is box [0, 16, 78, 72] in a 78 x 169 image
    assert ('class="cmp-marker" data-region="1" style="left:0.00%;top:9.47%;width:100.00%;height:42.60%"'
            in art)
    assert '<li data-regions="1"><span class="cmp-num">1</span><span class="cmp-outcome">fixed</span> ' \
           'Content column started 16 dp too low</li>' in art
    assert 'aria-label="Difference 1: Content column started 16 dp too low (fixed)"' in art


def test_compare_final_round_lists_remaining_once(sample_html):
    art = viewer(sample_html, "login--default")
    final = re.search(r'<ul class="cmp-notes" data-round="2">(.*?)</ul>', art, re.S).group(1)
    assert final.count("Field values are placeholder content") == 1      # an entry and a remaining line
    # an entry reads "left as is"; a remaining sentence with no entry is only "also noted"
    assert '<li><span class="cmp-outcome">left as is</span> Field values are placeholder content</li>' in final
    assert '<li class="cmp-also"><span class="cmp-outcome">also noted</span> Surface is the kept seeded theme tint' in final


def test_compare_round_without_differences_says_so(sample_html):
    art = viewer(sample_html, "login--loading")
    assert 'class="cmp-marker"' not in art


def test_fidelity_keeps_rtl_drops_strip(sample_html):
    fid = section(sample_html, "fidelity")
    assert ">difference<" not in fid and ">built<" not in fid
    assert ">RTL<" in fid and 'href="#compare"' in fid


def test_report_has_no_network_references(sample_html):
    assert not re.search(r'(?:src|href)="(?:https?:)?//', sample_html)
    assert "<script src" not in sample_html


def test_compare_unexplained_region(tmp_path):
    s = sample_copy(tmp_path)
    edit_json(s / "verify" / "login--loading" / "iter-1" / "score.json",
              lambda d: d.update(regions=[{"id": 1, "box": [10, 20, 30, 40], "share": 1.0}]))
    art = viewer(render(s, tmp_path), "login--loading")
    assert 'class="cmp-marker" data-region="1"' in art
    assert '<li data-regions="1"><span class="cmp-num">1</span><span class="cmp-outcome">not explained</span></li>' in art
    assert 'aria-label="Difference 1: not explained"' in art


def test_compare_old_run(tmp_path):
    s = sample_copy(tmp_path)
    for path in (s / "verify").glob("*/iter-*/score.json"):
        edit_json(path, lambda d: d.pop("regions", None) and None)

    def strip(d):
        for r in d["results"]:
            r.pop("differences", None)
    edit_json(s / "verify" / "summary.json", strip)
    html = render(s, tmp_path)
    assert section(html, "compare").count('<article class="cmp"') == 3
    assert 'class="cmp-marker"' not in html
    assert "Field values are placeholder content" in viewer(html, "login--default")


def test_compare_no_verify(tmp_path):
    s = sample_copy(tmp_path)
    shutil.rmtree(s / "verify")
    html = render(s, tmp_path)
    assert 'id="compare"' not in html and 'href="#compare"' not in html


def test_compare_unknown_region_number(tmp_path):
    s = sample_copy(tmp_path)

    def add(d):
        d["results"][0]["differences"].append(
            {"round": 1, "regions": [7], "text": "Stray note", "outcome": "left"})
    edit_json(s / "verify" / "summary.json", add)
    art = viewer(render(s, tmp_path), "login--default")
    assert "Stray note" in art and 'data-region="7"' not in art and 'data-regions="7"' not in art


def test_compare_malformed_regions(tmp_path):
    s = sample_copy(tmp_path)
    edit_json(s / "verify" / "login--error" / "iter-1" / "score.json", lambda d: d.update(regions="oops"))
    edit_json(s / "verify" / "login--loading" / "iter-1" / "score.json",
              lambda d: d.update(regions=[{"id": 1, "box": [-50, 10, 99999, 20]}, {"id": 2}, 5,
                                          {"id": 3, "box": [500, 500, 10, 10]}, {"id": True, "box": [1, 1, 5, 5]}]))
    edit_json(s / "verify" / "login--default" / "iter-1" / "score.json", lambda d: d.pop("size") and None)
    html = render(s, tmp_path)
    assert 'class="cmp-marker"' not in viewer(html, "login--error")
    assert 'class="cmp-marker"' not in viewer(html, "login--default")       # no size, so no positions
    art = viewer(html, "login--loading")
    assert 'data-region="1" style="left:0.00%;top:5.92%;width:100.00%;height:11.83%"' in art
    assert art.count('class="cmp-marker"') == 1


def test_compare_escapes_text(tmp_path):
    s = sample_copy(tmp_path)

    def evil(d):
        d["results"][0]["differences"][0]["text"] = '<script>alert(1)</script> "q" \'s'
        d["results"][0]["remaining"].append("<img src=x onerror=alert(2)>")
    edit_json(s / "verify" / "summary.json", evil)
    html = render(s, tmp_path)
    assert "<script>alert(1)" not in html and "<img src=x" not in html
    art = viewer(html, "login--default")
    assert "&lt;script&gt;alert(1)" in art
    for label in re.findall(r'aria-label="([^"]*)"', art):
        assert "<" not in label
    assert 'aria-label="Difference 1: &lt;script&gt;alert(1)&lt;/script&gt; &quot;q&quot; &#x27;s (fixed)"' in art


def test_compare_missing_round_image(tmp_path):
    s = sample_copy(tmp_path)
    (s / "verify" / "login--default" / "iter-1" / "rendered.png").unlink()
    art = viewer(render(s, tmp_path), "login--default")
    assert 'data-rounds="1"' in art and 'class="cmp-round"' not in art
    assert 'data-round="2" data-score="93.1"' in art


def test_compare_missing_design_keeps_old_strip(tmp_path):
    s = sample_copy(tmp_path)
    (s / "references" / "login--error.png").unlink()
    html = render(s, tmp_path)
    assert section(html, "compare").count('<article class="cmp"') == 2
    assert "design missing" in section(html, "fidelity")


def _image_widths(html_part):
    import base64
    import io
    from PIL import Image
    return [Image.open(io.BytesIO(base64.b64decode(uri))).width
            for uri in re.findall(r'src="data:image/png;base64,([^"]+)"', html_part)]


def test_compare_size_budget(tmp_path, monkeypatch):
    import sys
    from PIL import Image
    sys.path.insert(0, str(REPO / "scripts"))
    import report_render

    s = sample_copy(tmp_path)
    for png in list(s.glob("references/*.png")) + list((s / "verify").glob("*/iter-*/*.png")):
        img = Image.open(png).convert("RGB")
        img.resize((800, round(img.height * 800 / img.width))).save(png)
    template = report_render.DEFAULT_TEMPLATE.read_text(encoding="utf-8")

    def panels():
        art = viewer(report_render.render(report_render.Inputs(s), template), "login--default")
        design = _image_widths(re.search(r'<img class="cmp-design"[^>]*>', art).group(0))
        one, two = re.findall(r'<div class="cmp-round-panel".*?</div>', art, re.S)
        return design, _image_widths(one), _image_widths(two)

    assert panels() == ([720], [720, 720], [720, 720])
    monkeypatch.setattr(report_render, "COMPARE_BUDGET_BYTES", 1)
    assert panels() == ([720], [360, 360], [720, 720])


def test_compare_survives_malformed_differences_and_numbers(tmp_path):
    s = sample_copy(tmp_path)

    def bad(d):
        first = d["results"][0]
        first["differences"] = [
            {"round": 1, "regions": [1], "text": "List outcome", "outcome": []},
            {"round": 1, "regions": [1], "text": "Dict outcome", "outcome": {}},
            {"round": True, "regions": [1], "text": "Bool round", "outcome": "fixed"},
            "not an entry", None,
        ]
        d["results"][1]["iterations"] = 3000000
        d["results"][2]["differences"] = "nope"
    edit_json(s / "verify" / "summary.json", bad)
    # json writes NaN / Infinity and reads them back as floats
    edit_json(s / "verify" / "login--default" / "iter-1" / "score.json",
              lambda d: d.update(regions=[{"id": 1, "box": [float("nan"), 0, 10, 10]},
                                          {"id": 2, "box": [0, 0, float("inf"), 10]}]))
    edit_json(s / "verify" / "login--loading" / "iter-1" / "score.json",
              lambda d: d.update(size=[float("inf"), 169]))
    html = render(s, tmp_path)
    art = viewer(html, "login--default")
    assert "List outcome" in art and "Dict outcome" in art and "Bool round" not in art
    assert 'data-region="1"' not in art          # a NaN box is not a marker
    assert "inf" not in viewer(html, "login--loading").split("<img")[0]
    assert 'data-rounds="1"' in viewer(html, "login--error")


def test_compare_says_when_areas_were_not_measured(tmp_path):
    s = sample_copy(tmp_path)
    for path in (s / "verify").glob("*/iter-*/score.json"):
        edit_json(path, lambda d: d.pop("regions", None) and None)

    def strip(d):
        for r in d["results"]:
            r.pop("differences", None)
    edit_json(s / "verify" / "summary.json", strip)
    art = viewer(render(s, tmp_path), "login--default")
    round1 = re.search(r'<ul class="cmp-notes" data-round="1" hidden>(.*?)</ul>', art, re.S).group(1)
    assert "were not measured" in round1 and "No area" not in round1


def test_compare_says_when_nothing_was_large_enough(tmp_path):
    s = sample_copy(tmp_path)

    def strip(d):
        d["results"][1]["remaining"] = []
    edit_json(s / "verify" / "summary.json", strip)
    art = viewer(render(s, tmp_path), "login--error")         # measured: "regions": []
    assert "No area large enough to mark" in art and "were not measured" not in art


def test_compare_images_are_encoded_once(tmp_path, monkeypatch):
    import sys
    sys.path.insert(0, str(REPO / "scripts"))
    import report_render

    s = sample_copy(tmp_path)
    template = report_render.DEFAULT_TEMPLATE.read_text(encoding="utf-8")
    monkeypatch.setattr(report_render, "COMPARE_BUDGET_BYTES", 1)      # forces the second, smaller pass
    report_render.encode_image.cache_clear()
    report_render.render(report_render.Inputs(s), template)
    first = report_render.encode_image.cache_info()
    pngs = len(list(s.glob("references/*.png"))) + len(list((s / "verify").glob("*/*.png"))) \
        + len(list((s / "verify").glob("*/iter-*/*.png")))
    assert first.misses <= 2 * pngs               # each file at most at two widths, never per pass
    assert first.hits > 0
    report_render.render(report_render.Inputs(s), template)
    assert report_render.encode_image.cache_info().misses == first.misses


def test_compare_warns_when_still_over_budget(tmp_path, monkeypatch, capsys):
    import sys
    sys.path.insert(0, str(REPO / "scripts"))
    import report_render

    out = tmp_path / "r.html"
    monkeypatch.setattr(report_render, "COMPARE_BUDGET_BYTES", 1)
    assert report_render.main(["--sauces-dir", str(SAMPLE), "-o", str(out)]) == 0
    err = capsys.readouterr().err
    assert "compare view" in err and "--compare-width" in err
    monkeypatch.setattr(report_render, "COMPARE_BUDGET_BYTES", 5_000_000)
    assert report_render.main(["--sauces-dir", str(SAMPLE), "-o", str(out)]) == 0
    assert capsys.readouterr().err == ""


def test_compare_width_option(tmp_path):
    out = tmp_path / "r.html"
    bad = run_script("report_render.py", "--sauces-dir", str(SAMPLE), "-o", str(out), "--compare-width", "100")
    assert bad.returncode == 2 and not out.exists()
    ok = run_script("report_render.py", "--sauces-dir", str(SAMPLE), "-o", str(out), "--compare-width", "480")
    assert ok.returncode == 0, ok.stderr
