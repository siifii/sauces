"""Opt-in web fixture checks (`-m web`): install, build, test and capture the web fixtures.

Needs Node (npx) and network for `npm ci`. Select with `.venv/bin/pytest -m web`.
"""
import shutil
import subprocess
from pathlib import Path

import pytest

from conftest import REPO

pytestmark = [
    pytest.mark.web,
    pytest.mark.skipif(shutil.which("npx") is None, reason="npx not installed"),
]

SKIP_DIRS = ("node_modules", ".next", "dist", ".nuxt", ".output", ".svelte-kit")


def copy_web(name: str, tmp_path: Path) -> Path:
    """Copy examples/targets/<name> to tmp_path/<name>, leaving out build output."""
    dest = tmp_path / name
    shutil.copytree(REPO / "examples" / "targets" / name, dest,
                    ignore=shutil.ignore_patterns(*SKIP_DIRS))
    return dest


def run(cwd: Path, *cmd: str) -> bytes:
    """Run cmd in cwd; raise with its output on failure."""
    r = subprocess.run(list(cmd), cwd=cwd, capture_output=True, timeout=900)
    if r.returncode != 0:
        raise AssertionError(f"{' '.join(cmd)} failed ({r.returncode}):\n"
                             f"{r.stdout.decode(errors='replace')[-4000:]}\n"
                             f"{r.stderr.decode(errors='replace')[-4000:]}")
    return r.stdout


@pytest.mark.parametrize("name", ["web-react-vite", "web-react-next"])
def test_react_fixture_builds(name, tmp_path):
    app = copy_web(name, tmp_path)
    run(app, "npm", "ci", "--no-audit", "--no-fund")
    run(app, "npm", "run", "typecheck")
    run(app, "npm", "run", "build")
    if name == "web-react-vite":
        run(app, "npm", "test")


@pytest.mark.parametrize("name", ["web-vue-vite", "web-vue-nuxt"])
def test_vue_fixture_builds(name, tmp_path):
    app = copy_web(name, tmp_path)
    run(app, "npm", "ci", "--no-audit", "--no-fund")
    run(app, "npm", "run", "typecheck")
    run(app, "npm", "run", "build")
    if name == "web-vue-vite":
        run(app, "npm", "test")


@pytest.mark.parametrize("name", ["web-svelte-vite", "web-svelte-kit"])
def test_svelte_fixture_builds(name, tmp_path):
    app = copy_web(name, tmp_path)
    run(app, "npm", "ci", "--no-audit", "--no-fund")
    run(app, "npm", "run", "typecheck")
    run(app, "npm", "run", "build")
    if name == "web-svelte-vite":
        run(app, "npm", "test")


PLAYWRIGHT = "playwright@1.61.1"


def free_port() -> int:
    import socket
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_web_html_fixture_loads_in_both_directions(tmp_path):
    import sys
    import time
    from PIL import Image

    site = REPO / "examples" / "targets" / "web-html"
    port = free_port()
    server = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
                              cwd=site, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1)
        for lang in ("en", "ar"):
            out = tmp_path / f"{lang}.png"
            run(tmp_path, "npx", "-y", PLAYWRIGHT, "screenshot", "--viewport-size=390,844",
                "--wait-for-timeout=500", f"http://127.0.0.1:{port}/?lang={lang}", str(out))
            with Image.open(out) as im:
                assert im.size == (390, 844)
    finally:
        server.terminate()
        server.wait()
    assert not (site / "package.json").exists()
    assert not (site / "node_modules").exists()


def capture_script(dest: Path) -> Path:
    """Write the capture script exactly as skills/verify/references/web-capture.md gives it."""
    import re
    text = (REPO / "skills/verify/references/web-capture.md").read_text()
    script = re.search(r"```js\n(.*?)```", text, re.S).group(1)
    path = dest / "capture.cjs"
    path.write_text(script)
    return path


def test_capture_matches_frame_size_and_scores(tmp_path):
    import json
    import sys
    import time
    from PIL import Image

    designs = REPO / "examples" / "designs"
    script = capture_script(tmp_path)
    port = free_port()
    server = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
                              cwd=designs, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1)
        out = tmp_path / "rendered.png"
        url = f"http://127.0.0.1:{port}/login-web/src/default.html"
        stdout = run(tmp_path, "npx", "-y", "-p", PLAYWRIGHT, "-c",
                     f'NODE_PATH="$(dirname "$(dirname "$(command -v playwright)")")" '
                     f'node "{script}" "{url}" "{out}" 1440 900 1')
    finally:
        server.terminate()
        server.wait()
    report = json.loads(stdout.decode().strip().splitlines()[-1])
    assert report["console_errors"] == [] and report["failed_requests"] == []
    with Image.open(out) as im:
        assert im.size == (1440, 900)
    assert (tmp_path / "full.png").is_file()
    r = subprocess.run([sys.executable, "-I", str(REPO / "scripts/visual_diff.py"), str(out),
                        str(REPO / "examples/designs/login-web/login@1440--default.png"),
                        "--out-dir", str(tmp_path / "diff"), "--threshold", "90"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr  # the sample renders itself: must pass
    assert float(r.stdout.split()[0]) >= 90


CREATE_VITE = "create-vite@9.4.0"


def test_vite_template_builds(tmp_path):
    run(tmp_path, "npx", "-y", CREATE_VITE, "web-app", "--template", "react-ts", "--no-interactive")
    run(tmp_path / "web-app", "npm", "install", "--no-audit", "--no-fund")
    run(tmp_path / "web-app", "npm", "run", "build")


def test_render_design_session_direction(tmp_path):
    """A design-session screen renders through the verify capture script from a file:// URL."""
    import json
    from PIL import Image

    page = REPO / "tests" / "data" / "design_check" / "clean" / "home.html"
    script = capture_script(tmp_path)
    out = tmp_path / "home@390.png"
    stdout = run(tmp_path, "npx", "-y", "-p", PLAYWRIGHT, "-c",
                 f'NODE_PATH="$(dirname "$(dirname "$(command -v playwright)")")" '
                 f'node "{script}" "{page.as_uri()}" "{out}" 390 844 1')
    report = json.loads(stdout.decode().strip().splitlines()[-1])
    assert report["console_errors"] == [] and report["failed_requests"] == []
    assert report["a11y"]["missing_names"] == []
    with Image.open(out) as im:
        assert im.size == (390, 844)


def test_capture_reports_a11y_findings(tmp_path):
    """capture.cjs flags unlabelled interactive controls and low-contrast text in rendered DOM."""
    import json

    page = tmp_path / "a11y.html"
    page.write_text(
        "<!doctype html><html lang='en'><head><style>"
        "body{background:#ffffff;color:#111111;font-family:sans-serif;font-size:16px}"
        ".muted{color:#cccccc}"
        "button:focus-visible{outline:none}"
        "</style></head><body>"
        "<p class='muted'>Hard to read</p>"
        "<button type='button'><svg width='16' height='16'></svg></button>"
        "</body></html>"
    )
    script = capture_script(tmp_path)
    out = tmp_path / "a11y.png"
    stdout = run(tmp_path, "npx", "-y", "-p", PLAYWRIGHT, "-c",
                 f'NODE_PATH="$(dirname "$(dirname "$(command -v playwright)")")" '
                 f'node "{script}" "{page.as_uri()}" "{out}" 390 400 1')
    report = json.loads(stdout.decode().strip().splitlines()[-1])
    a11y = report["a11y"]
    assert a11y["missing_names"], a11y
    assert a11y["low_contrast"], a11y
    assert a11y["focus_not_visible"], a11y
