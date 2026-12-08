import json
import sys
import time

import numpy as np
import pytest
from PIL import Image

from conftest import run_script

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "scripts"))
import visual_diff  # noqa: E402


def _gradient(w, h):
    x = np.linspace(0, 255, w, dtype=np.float64)[None, :]
    y = np.linspace(0, 255, h, dtype=np.float64)[:, None]
    r = np.broadcast_to(x, (h, w))
    g = np.broadcast_to(y, (h, w))
    b = (r + g) / 2
    return np.stack([r, g, b], axis=-1).astype(np.uint8)


def _save(arr, path):
    Image.fromarray(arr).save(path)
    return str(path)


def _run(tmp_path, rendered, reference, *extra):
    out = tmp_path / "out"
    r = run_script("visual_diff.py", rendered, reference, "--out-dir", str(out), *extra)
    return r, out


def test_identical_is_100(tmp_path):
    p = _save(_gradient(60, 80), tmp_path / "a.png")
    r, out = _run(tmp_path, p, p)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "100.0"
    data = json.loads((out / "score.json").read_text())
    assert data["score"] == 100.0 and data["passed"] is True and data["version"] == 1


def test_inverted_is_low(tmp_path):
    a = _gradient(60, 80)
    ra = _save(a, tmp_path / "a.png")
    rb = _save(255 - a, tmp_path / "b.png")
    r, out = _run(tmp_path, ra, rb)
    assert float(r.stdout.strip()) < 30


def test_size_mismatch_resizes(tmp_path):
    small = _save(_gradient(390, 844), tmp_path / "s.png")
    big = _save(_gradient(780, 1688), tmp_path / "b.png")
    r, out = _run(tmp_path, small, big)
    assert r.returncode in (0, 1), r.stderr
    data = json.loads((out / "score.json").read_text())
    assert data["size"] == [780, 1688]
    assert Image.open(out / "diff.png").size == (780, 1688)


def test_rgba_transparent_vs_white_is_100(tmp_path):
    t = _save(np.zeros((40, 40, 4), dtype=np.uint8), tmp_path / "t.png")
    w = _save(np.full((40, 40, 3), 255, dtype=np.uint8), tmp_path / "w.png")
    r, out = _run(tmp_path, t, w)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "100.0"


def test_writes_outputs_and_exit_code(tmp_path):
    a = _gradient(60, 80)
    ra = _save(a, tmp_path / "a.png")
    rb = _save(255 - a, tmp_path / "b.png")
    r, out = _run(tmp_path, ra, rb)
    assert r.returncode == 1
    data = json.loads((out / "score.json").read_text())
    assert data["passed"] is False
    assert (out / "diff.png").exists()
    assert set(data) == {"version", "score", "pixel_similarity", "ssim", "threshold", "passed", "size",
                         "regions"}


def test_threshold_lowered_passes(tmp_path):
    a = _gradient(60, 80)
    ra = _save(a, tmp_path / "a.png")
    rb = _save(255 - a, tmp_path / "b.png")
    r, _ = _run(tmp_path, ra, rb, "--threshold", "0")
    assert r.returncode == 0


def test_bad_inputs_exit_2(tmp_path):
    p = _save(_gradient(20, 20), tmp_path / "a.png")
    r, _ = _run(tmp_path, str(tmp_path / "missing.png"), p)
    assert r.returncode == 2 and "cannot read image" in r.stderr
    r, _ = _run(tmp_path, p, p, "--threshold", "101")
    assert r.returncode == 2


def test_tiny_reference_uses_pixel_similarity():
    a = np.zeros((5, 5, 3), dtype=np.uint8)
    assert visual_diff.ssim(a, a) == 1.0
    assert visual_diff.score(1.0, 1.0) == 100.0


def test_large(tmp_path):
    rng = np.random.default_rng(0)
    a = rng.integers(0, 256, (1688, 780, 3), dtype=np.uint8)
    b = np.clip(a.astype(int) + 10, 0, 255).astype(np.uint8)
    pa, pb = _save(a, tmp_path / "a.png"), _save(b, tmp_path / "b.png")
    t = time.time()
    r, _ = _run(tmp_path, pa, pb)
    assert r.returncode in (0, 1), r.stderr
    assert time.time() - t < 5


def _mask(h, w, *boxes):
    m = np.zeros((h, w), dtype=bool)
    for x, y, bw, bh in boxes:
        m[y:y + bh, x:x + bw] = True
    return m


def test_regions_empty_for_identical():
    assert visual_diff.find_regions(_mask(400, 400)) == []


def test_regions_one_block_is_one_box():
    (r,) = visual_diff.find_regions(_mask(400, 400, (100, 200, 120, 40)))
    x, y, w, h = r["box"]
    assert r["id"] == 1 and r["share"] == 1.0
    assert x <= 100 and y <= 200 and x + w >= 220 and y + h >= 240   # covers the block
    assert w <= 120 + 20 and h <= 40 + 20                            # within one cell of it


def test_regions_two_blocks_ordered_by_share():
    rs = visual_diff.find_regions(_mask(400, 400, (20, 20, 40, 40), (200, 200, 150, 150)))
    assert [r["id"] for r in rs] == [1, 2]
    assert rs[0]["box"][0] >= 190 and rs[0]["share"] > rs[1]["share"]


def test_regions_ignore_speckle():
    m = _mask(400, 400)
    m[::37, ::41] = True                      # isolated single pixels, like antialiasing
    assert visual_diff.find_regions(m) == []


def test_regions_whole_image_is_one_box():
    (r,) = visual_diff.find_regions(np.ones((400, 400), dtype=bool))
    assert r["box"] == [0, 0, 400, 400]


def test_regions_capped_and_inside_image():
    boxes = [(x, y, 20, 20) for x in range(10, 400, 60) for y in range(10, 400, 60)]
    rs = visual_diff.find_regions(_mask(400, 400, *boxes), min_share=0.0)
    assert len(rs) == visual_diff.REGION_MAX
    assert [r["id"] for r in rs] == list(range(1, visual_diff.REGION_MAX + 1))
    for r in rs:
        x, y, w, h = r["box"]
        assert 0 <= x and 0 <= y and x + w <= 400 and y + h <= 400 and w > 0 and h > 0


def test_regions_many_small_areas_keep_the_largest():
    # 60 equal rows that differ, as in a long list: each holds under 2% of the differing pixels
    m = _mask(3000, 390, *[(40, 20 + 48 * i, 200, 16) for i in range(60)])
    rs = visual_diff.find_regions(m)
    assert len(rs) == visual_diff.REGION_MAX
    assert all(r["box"][2] >= 200 for r in rs)


def test_regions_tiny_image_does_not_crash():
    rs = visual_diff.find_regions(np.ones((5, 5), dtype=bool))
    assert [r["box"] for r in rs] == [[0, 0, 5, 5]]


def test_score_json_has_regions(tmp_path):
    ref = _gradient(200, 200)
    rend = ref.copy()
    rend[50:90, 60:140] = 0
    r, out = _run(tmp_path, _save(rend, tmp_path / "a.png"), _save(ref, tmp_path / "b.png"))
    data = json.loads((out / "score.json").read_text())
    assert data["version"] == 1 and len(data["regions"]) == 1
    x, y, w, h = data["regions"][0]["box"]
    assert x <= 60 and y <= 50 and x + w >= 140 and y + h >= 90


def test_score_json_regions_empty_when_identical(tmp_path):
    p = _save(_gradient(60, 80), tmp_path / "a.png")
    r, out = _run(tmp_path, p, p)
    assert json.loads((out / "score.json").read_text())["regions"] == []


def test_crops_sheet_shows_each_region(tmp_path):
    from PIL import Image
    ref = Image.new("RGB", (200, 300), "white")
    rend = ref.copy()
    rend.paste((0, 0, 0), (20, 40, 80, 70))
    rend.paste((255, 0, 0), (120, 200, 180, 260))
    ref.save(tmp_path / "ref.png")
    rend.save(tmp_path / "rend.png")
    r = run_script("visual_diff.py", str(tmp_path / "rend.png"), str(tmp_path / "ref.png"),
                   "--out-dir", str(tmp_path / "o"), "--crops")
    assert r.returncode in (0, 1), r.stderr
    regions = json.loads((tmp_path / "o/score.json").read_text())["regions"]
    assert len(regions) == 2
    sheet = Image.open(tmp_path / "o/crops.png")
    assert sheet.height < 300  # much smaller than the two full images


def test_no_crops_without_flag_or_regions(tmp_path):
    from PIL import Image
    Image.new("RGB", (50, 50), "white").save(tmp_path / "a.png")
    run_script("visual_diff.py", str(tmp_path / "a.png"), str(tmp_path / "a.png"),
               "--out-dir", str(tmp_path / "o"), "--crops")
    assert not (tmp_path / "o/crops.png").exists()
