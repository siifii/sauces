#!/usr/bin/env python3
"""Score Sauces pipeline runs on the example fixtures (milestone evals).

Score mode (default) reads <results>/<fixture>/ for each fixture: the .sauces/
working state a `/sauces:cook` run left there, and the project's code. It prints
a markdown table:

  | fixture | mode | builds | rendered | lint | fidelity(default) | reuse decisions | todos | PASS |

  mode               create (scaffolded), follow (existing project) or the profile mode
  builds             --builds-cmd exits 0 in the project folder. Without it: flutter
                     analyze (flutter); npm ci + npm run build (+ typecheck when the
                     script exists) (web-react, web-vue, web-svelte); no html-parse lint finding in the
                     project's HTML files (web-html)
  rendered           verify rendered every manifest screen state, once each
  lint               lint_generated.py is clean on generated and changed UI source
  fidelity(default)  verify score of the first screen's default state; for web
                     platforms the lowest default-state score across all breakpoint
                     screens (login@390, login@1440, ...)
  reuse decisions    plan items by decision (reuse / extend / new)
  todos              entries in .sauces/todos.json
  design             only when a result has .sauces/identity/approved/ (a design
                     session ran): design_check.py is clean on approved/*.html, with
                     identity.json accepted_contrast pairs passed as --accept
  PASS               builds and rendered and lint and fidelity >= 90 (and design
                     when shown); --run also requires cook to exit successfully

--design-session BRIEF_DIR (with --run --fixtures empty, never with --design) copies
BRIEF_DIR/brief.md to .sauces/eval-brief.md and runs `claude -p "/sauces:design"`
instead of cook: the design skill answers its interview from the brief, approves
direction 1 and then runs cook on the approved screens itself.

--run first copies each fixture from examples/targets/ to <results>/<fixture>/,
git-inits it, writes .sauces/eval-approve (no questions: the plan is
auto-approved, and cook deletes the file when it finishes) and runs
`claude -p "/sauces:cook <design>"` there with this plugin. That costs tokens,
needs network and takes a long time per fixture.

  lint uses the same allow globs as the build skill: theme/, l10n/, *_strings.dart
  by default, plus color literals in the tokens folder and theme.tokens_source.

Stdlib only. Exit codes: 0 every row passes, 1 a row fails, 2 usage error,
4 missing external tool (claude for --run).
"""
import argparse
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HEADER = ("| fixture | mode | builds | rendered | lint | fidelity(default) "
          "| reuse decisions | todos | PASS |")
RULE = "|---|---|---|---|---|---|---|---|---|"
PASS_SCORE = 90.0
SKIP_DIRS = {".dart_tool", "build", "gen", ".git", ".sauces", "node_modules", "Pods", ".expo", ".gradle", "DerivedData",
             "dist", ".next", "out", "_site", ".astro", "coverage", ".svelte-kit"}


def load(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return None


SOURCE_EXTENSIONS = {
    "flutter": {".dart"},
    "android-compose": {".kt"},
    "kmp-cmp": {".kt"},
    "ios-swiftui": {".swift"},
    "react-native": {".js", ".jsx", ".ts", ".tsx"},
    "web-react": {".js", ".jsx", ".ts", ".tsx", ".css", ".scss"},
    "web-vue": {".vue", ".js", ".ts", ".css", ".scss"},
    "web-svelte": {".svelte", ".js", ".ts", ".css", ".scss"},
    "web-html": {".html", ".htm", ".css", ".js", ".mjs", ".njk", ".liquid", ".astro"},
}
WEB_PLATFORMS = ("web-react", "web-vue", "web-svelte", "web-html")



def select_project(profile, plan):
    matches = [
        project for project in profile.get("projects", [])
        if project.get("platform") == plan.get("platform")
        and ("project_root" not in plan or project.get("root") == plan["project_root"])
    ]
    return matches[0] if len(matches) == 1 else {}


def source_files(root, project, entries, platform):
    """Find changed and generated UI files and surface missing recorded paths."""
    extensions = SOURCE_EXTENSIONS.get(platform, set())
    files, missing = set(), []
    for entry in entries:
        path = root / entry
        if not path.exists() and project is not None:
            path = project / entry
        if path.is_dir():
            for folder, dirs, names in os.walk(path):
                dirs[:] = [name for name in dirs if name not in SKIP_DIRS]
                files.update(Path(folder) / name for name in names
                             if Path(name).suffix in extensions)
        elif path.is_file():
            if path.suffix in extensions:
                files.add(path)
        else:
            missing.append(entry)
    return sorted(str(file.relative_to(root)) for file in files), missing


def color_globs(root, profile, plan):
    globs = ["**/tokens/**", "**/Tokens/**"]
    source = (profile.get("theme") or {}).get("tokens_source")
    if source:
        path = root / source
        if not path.exists():
            path = root / profile.get("root", ".") / source
        if path.exists() and path.resolve().is_relative_to(root.resolve()):
            relative = path.resolve().relative_to(root.resolve()).as_posix()
            globs.append(f"{relative}/**" if path.is_dir() else relative)
    planned_tokens = {
        item["path"] for item in plan.get("items", [])
        if item.get("decision") == "token" and item.get("path")
    }
    return globs + sorted(planned_tokens)


def changed_line_ranges(root, file):
    """Return added/modified ranges, or None if there is no trusted baseline."""
    try:
        tracked = subprocess.run(["git", "cat-file", "-e", f"HEAD:{file}"],
                                 cwd=root, capture_output=True)
        if tracked.returncode:
            return None
        diff = subprocess.run(["git", "diff", "--no-ext-diff", "--no-textconv",
                               "-U0", "HEAD", "--", file],
                              cwd=root, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    hunks = re.findall(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", diff.stdout, re.M)
    return [range(int(start), int(start) + int(count or 1)) for start, count in hunks]


def run_lint(root, files, allow_colors, platform, changed_files=()):
    if not files:
        return True, "✓"
    flags = [arg for glob in allow_colors for arg in ("--allow-colors", glob)]
    r = subprocess.run(
        [sys.executable, "-I", str(REPO / "scripts" / "lint_generated.py"), "--platform", platform,
         *flags, *files],
        cwd=root, capture_output=True, text=True)
    if r.returncode == 0:
        return True, "✓"
    try:
        findings = json.loads(r.stdout)["findings"]
        ranges = {file: changed_line_ranges(root, file)
                  for file in {finding["file"] for finding in findings} & set(changed_files)}
        count = sum(ranges.get(finding["file"]) is None
                    or any(finding["line"] in hunk for hunk in ranges[finding["file"]])
                    for finding in findings)
    except (ValueError, KeyError, TypeError):
        return False, "✗ error"
    return (False, f"✗ {count}") if count else (True, "✓")


def run_builds(project, cmd):
    if project is None or not project.is_dir():
        return False
    try:
        r = subprocess.run(shlex.split(cmd), cwd=project, capture_output=True, text=True,
                           timeout=1800)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return r.returncode == 0


def web_node_build_cmd(project):
    """npm ci (+ typecheck if the project has one) + npm run build; shared by web-react,
    web-vue and web-svelte, whose generated projects all use npm scripts."""
    package = load(project / "package.json") if project is not None else None
    steps = ["npm ci --no-audit --no-fund"]
    if "typecheck" in ((package or {}).get("scripts") or {}):
        steps.append("npm run typecheck")
    steps.append("npm run build")
    return "sh -c " + shlex.quote(" && ".join(steps))


def web_react_build_cmd(project):
    return web_node_build_cmd(project)


def web_vue_build_cmd(project):
    return web_node_build_cmd(project)


def html_parses(project):
    """web-html default build check: no html-parse finding in the project's HTML pages."""
    if project is None or not project.is_dir():
        return False
    pages = [str(path) for path in project.rglob("*")
             if path.suffix in (".html", ".htm") and not set(path.parts) & SKIP_DIRS]
    if not pages:
        return False
    r = subprocess.run(
        [sys.executable, "-I", str(REPO / "scripts" / "lint_generated.py"),
         "--platform", "web-html", *pages], capture_output=True, text=True)
    try:
        findings = json.loads(r.stdout)["findings"]
    except (ValueError, KeyError):
        return False
    return not any(finding["rule"] == "html-parse" for finding in findings)


def score_fixture(root, name, builds_cmd, require_captures=False):
    sauces = root / ".sauces"
    if not sauces.is_dir():
        return [name, "not run", "–", "–", "–", "–", "–", "–", "FAIL"], False
    profile = load(sauces / "project-profile.json") or {}
    state = load(sauces / "state.json") or {}
    plan = load(sauces / "plan.json") or {}
    summary = load(sauces / "verify" / "summary.json") or {}
    todos = load(sauces / "todos.json")
    selected = select_project(profile, plan)
    platform = selected.get("platform")
    project = root / selected.get("root", ".") if selected else None
    generated = state.get("generated_files", [])
    changed = state.get("changed_files", [])

    if selected.get("root") in set(generated) - {"."}:
        mode = "create"
    elif profile.get("mode") == "existing":
        mode = "follow"
    else:
        mode = profile.get("mode", "–")

    command = builds_cmd
    if command is None and platform == "flutter":
        command = "flutter analyze --no-fatal-infos --no-fatal-warnings"
    if command is None and platform in ("web-react", "web-vue", "web-svelte"):
        command = web_node_build_cmd(project)
    if command is None and platform == "web-html":
        builds = html_parses(project)
    else:
        builds = bool(command) and run_builds(project, command)
    results = summary.get("results", [])
    manifest = load(sauces / "manifest.json") or {}
    screens = manifest.get("screens", [])
    expected = {f"{s.get('id')}--{st.get('id')}"
                for s in screens for st in s.get("states", [])}
    ids = [r.get("id") for r in results]
    rendered = (bool(screens) and summary.get("platform") == platform
                and all(s.get("id") and s.get("states")
                        and all(st.get("id") for st in s["states"]) for s in screens)
                and bool(results) and all(r.get("rendered") for r in results)
                and len(ids) == len(set(ids)) and expected <= set(ids))
    if require_captures:
        rtl = selected.get("localization", {}).get("rtl", False)
        narrowest = {}  # web: the RTL pass runs only at each screen's narrowest width
        for s in screens:
            if platform in WEB_PLATFORMS and isinstance(s.get("breakpoint"), int):
                base = s.get("base", s.get("id"))
                if base not in narrowest or s["breakpoint"] < narrowest[base][0]:
                    narrowest[base] = (s["breakpoint"], s.get("id"))
        rtl_screens = {screen_id for _, screen_id in narrowest.values()}
        rendered = rendered and all(
            has_capture(sauces, result,
                        rtl=rtl and (not rtl_screens or result.get("screen") in rtl_screens))
            and result.get("passed") is True and result.get("nondeterministic") is False
            for result in results
        )
    generated_source, missing_generated = source_files(root, project, generated, platform)
    changed_source, missing_changed = source_files(root, project, changed, platform)
    missing = set(missing_generated) | set(missing_changed)
    lint_ok, lint_cell = run_lint(root, sorted(set(generated_source) | set(changed_source)),
                                color_globs(root, selected, plan), platform,
                                set(changed_source) - set(generated_source))
    if missing:
        lint_ok, lint_cell = False, f"✗ {len(missing)} missing"

    if platform in WEB_PLATFORMS:
        defaults = [r.get("score") for r in results if r.get("state") == "default"]
        score = (min(defaults) if defaults and all(isinstance(x, (int, float)) for x in defaults)
                 else None)
    else:
        default = next((r for r in results if r.get("state") == "default"), None)
        score = default.get("score") if default else None
    fidelity = f"{score:.1f}" if isinstance(score, (int, float)) else "–"

    counts = {}
    for item in plan.get("items", []):
        d = item.get("decision")
        if d in ("reuse", "extend", "new"):
            counts[d] = counts.get(d, 0) + 1
    reuse = " · ".join(f"{counts[d]} {d}" for d in ("reuse", "extend", "new") if d in counts) or "–"
    todo_count = str(len(todos)) if isinstance(todos, list) else "–"

    passed = (builds and rendered and lint_ok
              and isinstance(score, (int, float)) and score >= PASS_SCORE)
    mark = lambda ok: "✓" if ok else "✗"
    return [name, mode, mark(builds), mark(rendered), lint_cell, fidelity, reuse, todo_count,
            "PASS" if passed else "FAIL"], passed


def has_png(path):
    try:
        with path.open("rb") as stream:
            header = stream.read(24)
    except OSError:
        return False
    return (len(header) == 24 and header.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR")
            and int.from_bytes(header[16:20], "big") > 0
            and int.from_bytes(header[20:24], "big") > 0)


def has_capture(sauces, result, rtl):
    iteration = result.get("iterations")
    state_id = result["id"]
    if type(iteration) is not int or iteration < 1 or Path(state_id).name != state_id:
        return False
    state = sauces / "verify" / state_id
    return (has_png(state / f"iter-{iteration}" / "rendered.png")
            and (not rtl or (result.get("rtl_issues") == [] and has_png(state / "rtl.png"))))


def git(dest, *args):
    subprocess.run(["git", *args], cwd=dest, check=True, capture_output=True)


def design_cell(root):
    """'✓' when design_check.py is clean on the approved session screens, else '✗'."""
    identity_dir = Path(root) / ".sauces" / "identity"
    pages = sorted((identity_dir / "approved").glob("*.html"))
    if not pages:
        return "✗"
    identity = load(identity_dir / "identity.json") or {}
    accept = [a for a in identity.get("accepted_contrast", []) if isinstance(a, str)]
    r = subprocess.run([sys.executable, "-I", str(REPO / "scripts" / "design_check.py"),
                        *(arg for a in accept for arg in ("--accept", a)), *map(str, pages)],
                       capture_output=True, text=True)
    return "✓" if r.returncode == 0 else "✗"


def run_fixture(name, dest, design, timeout, create_platform=None, bare=False, brief=None):
    src = REPO / "examples" / "targets" / name
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns(
        ".git", ".sauces", ".dart_tool", ".gradle", ".kotlin", ".expo", "node_modules",
        "build", "dist", "Pods", "DerivedData", "xcuserdata", "local.properties",
    ))
    git(dest, "init", "-q")
    git(dest, "config", "user.name", "Sauces Eval")
    git(dest, "config", "user.email", "eval@sauces.invalid")
    git(dest, "add", "-A")
    git(dest, "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null",
        "commit", "-q", "-m", "fixture")
    (dest / ".sauces").mkdir(exist_ok=True)
    (dest / ".sauces" / "eval-approve").write_text("")
    if create_platform:
        (dest / ".sauces" / "eval-scaffold.json").write_text(
            json.dumps({"platform": create_platform, "bare": bare}))
    if brief:
        shutil.copyfile(brief, dest / ".sauces" / "eval-brief.md")
    prompt = "/sauces:design" if brief else f'/sauces:cook "{design}"'
    cmd = ["claude", "-p", prompt, "--plugin-dir", str(REPO),
           "--permission-mode", "bypassPermissions",
           "--strict-mcp-config", "--mcp-config", json.dumps({"mcpServers": {}})]
    env = dict(os.environ)
    venv_bin = REPO / ".venv" / "bin"
    if venv_bin.is_dir():
        env["PATH"] = f"{venv_bin}{os.pathsep}{env.get('PATH', '')}"
    log = dest.parent / f"{name}.log"
    print(f"▸ {name}: running {prompt.split()[0]} (log: {log})", file=sys.stderr)
    proc = subprocess.Popen(cmd, cwd=dest, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, env=env, start_new_session=True)
    try:
        out, _ = proc.communicate(timeout=timeout)
    except BaseException:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        out, _ = proc.communicate()
        log.write_text((out or "") + "\n[eval] killed: timeout or interrupt\n")
        print(f"✗ {name}: cook did not finish", file=sys.stderr)
        return False
    log.write_text(out or "")
    print(f"{'✓' if proc.returncode == 0 else '✗'} {name}: cook exited {proc.returncode}",
          file=sys.stderr)
    return proc.returncode == 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", action="store_true",
                   help="run /sauces:cook on fresh fixture copies first (costs tokens)")
    p.add_argument("--fixtures", default="flutter-bloc,empty",
                   help="comma-separated names under examples/targets/ (default: %(default)s)")
    p.add_argument("--design", help="design input for --run (default: examples/designs/login)")
    p.add_argument("--design-session", metavar="BRIEF_DIR",
                   help="run /sauces:design with BRIEF_DIR/brief.md as the interview answers "
                        "(needs --run --fixtures empty; never with --design)")
    p.add_argument("--results", help="folder holding one <fixture>/ result each; "
                                     "with --run it must be new or empty (default: a temp folder)")
    p.add_argument("--builds-cmd", help="verification command run in the selected project; "
                   "required for non-Flutter targets")
    p.add_argument("--create-platform", choices=SOURCE_EXTENSIONS,
                   help="scaffold this platform during --run on the empty fixture")
    p.add_argument("--bare", action="store_true",
                   help="use the bare React Native template with --create-platform react-native")
    p.add_argument("--require-captures", action="store_true",
                   help="require a PNG and a deterministic passing score for each state")
    p.add_argument("--timeout", type=int, default=3600, help="seconds per cook run (default: 3600)")
    p.add_argument("--out", help="also write the table to this markdown file")
    args = p.parse_args(argv)

    fixtures = [f.strip() for f in args.fixtures.split(",") if f.strip()]
    if not fixtures:
        print("--fixtures is empty", file=sys.stderr)
        return 2

    if args.create_platform and (not args.run or fixtures != ["empty"]):
        p.error("--create-platform requires --run --fixtures empty")
    if args.bare and args.create_platform != "react-native":
        p.error("--bare requires --create-platform react-native")
    brief = None
    if args.design_session:
        if not args.run or fixtures != ["empty"]:
            p.error("--design-session requires --run --fixtures empty")
        if args.design:
            p.error("--design-session is for runs with no design; drop --design")
        brief = Path(args.design_session) / "brief.md"
        brief = (brief if brief.is_absolute() else REPO / brief).resolve()
        if not brief.is_file():
            p.error(f"brief not found: {brief}")

    run_status = {}
    if args.run:
        if shutil.which("claude") is None:
            print("claude CLI not found on PATH; --run needs it.", file=sys.stderr)
            return 4
        unknown = [f for f in fixtures if not (REPO / "examples" / "targets" / f).is_dir()]
        if unknown:
            print(f"unknown fixture(s): {', '.join(unknown)}", file=sys.stderr)
            return 2
        design = Path(args.design or "examples/designs/login")
        design = (design if design.is_absolute() else REPO / design).resolve()
        if not brief and not design.exists():
            print(f"design not found: {design}", file=sys.stderr)
            return 2
        results = Path(args.results) if args.results else Path(tempfile.mkdtemp(prefix="sauces-eval-"))
        if results.exists() and any(results.iterdir()):
            print(f"results folder is not empty: {results}", file=sys.stderr)
            return 2
        results.mkdir(parents=True, exist_ok=True)
        print("Note: --run calls claude once per fixture. It costs tokens, needs network "
              f"and can take a long time. Results go to {results}", file=sys.stderr)
        for name in fixtures:
            run_status[name] = run_fixture(name, results / name, design, args.timeout,
                                           args.create_platform, args.bare, brief)
    else:
        if not args.results:
            print("--results is required without --run", file=sys.stderr)
            return 2
        results = Path(args.results)
        if not results.is_dir():
            print(f"results folder not found: {results}", file=sys.stderr)
            return 2

    show_design = bool(brief) or any(
        (results / n / ".sauces" / "identity" / "approved").is_dir() for n in fixtures)
    header, rule = HEADER, RULE
    if show_design:
        header = HEADER.replace("| PASS |", "| design | PASS |")
        rule = RULE + "---|"
    lines = [header, rule]
    all_passed = True
    for name in fixtures:
        cells, passed = score_fixture(results / name, name, args.builds_cmd, args.require_captures)
        if show_design:
            design_ok = design_cell(results / name)
            cells.insert(-1, design_ok)
            passed &= design_ok == "✓"
        if args.create_platform:
            sauces = results / name / ".sauces"
            plan = load(sauces / "plan.json") or {}
            if cells[1] != "create" or plan.get("platform") != args.create_platform:
                passed = False
        if args.run and not run_status[name]:
            passed = False
        if not passed:
            cells[-1] = "FAIL"
        all_passed &= passed
        lines.append("| " + " | ".join(cells) + " |")
    table = "\n".join(lines) + "\n"
    print(table, end="")
    if args.out:
        Path(args.out).write_text(table)
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
