import json

from conftest import REPO, run_script

VERSION = json.loads((REPO / ".claude-plugin/plugin.json").read_text())["version"]


def test_up_to_date_prints_version_only(tmp_path):
    r = run_script("version_check.py", "--root", str(tmp_path), "--latest", f"v{VERSION}")
    assert r.returncode == 0 and r.stdout.strip() == f"Sauces v{VERSION}"


def test_newer_release_says_how_to_update(tmp_path):
    r = run_script("version_check.py", "--root", str(tmp_path), "--latest", "v99.0.0")
    assert r.returncode == 0
    assert "v99.0.0 is out" in r.stdout and "claude plugin update sauces@sauces" in r.stdout


def test_fresh_cache_skips_network(tmp_path):
    import time
    (tmp_path / ".sauces").mkdir()
    (tmp_path / ".sauces/version-check.json").write_text(
        json.dumps({"checked_at": time.time(), "latest": "v99.1.0"}))
    r = run_script("version_check.py", "--root", str(tmp_path))
    assert "v99.1.0 is out" in r.stdout


def test_version_check_keeps_sauces_out_of_git(tmp_path):
    run_script("version_check.py", "--root", str(tmp_path), "--latest", "v0.0.1")
    assert (tmp_path / ".sauces/.gitignore").read_text().strip().endswith("*")
