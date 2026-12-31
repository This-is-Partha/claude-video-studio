"""Scene engine tests (v4.6): render tiny, both formats, QA, anatomy.
Run: python tests/test_scene_engine.py  (or pytest)"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))
import layers
import puppet
import scene_engine
import scene_painter
from PIL import Image

SPEC = {
    "characters": {"ari": {"preset": "folk_boy"},
                   "nila": {"preset": "folk_girl"}},
    "scenes": [
        {"scene": "room", "dur": 1.2, "caption": "Good morning!",
         "camera": {"zoom": [1.0, 1.15]},
         "cast": [{"who": "ari", "x": 0.42, "action": "wave"}]},
        {"scene": "rooftop", "dur": 1.4, "caption": "Run!",
         "camera": {"pan": [-0.05, 0.05]},
         "cast": [{"who": "ari", "from": 0.15, "to": 0.65, "action": "run"},
                  {"who": "nila", "x": 0.8, "action": "wave"}]},
        {"scene": "night", "dur": 1.2, "particles": "stars",
         "cast": [{"who": "nila", "x": 0.5, "action": "idle",
                   "expr": "shy"}]},
    ],
}


def test_validate():
    assert scene_engine.validate(SPEC) == []
    bad = {"characters": {}, "scenes": [
        {"scene": "moon", "dur": 1, "cast": [{"who": "x", "height": 2.0}]}]}
    assert len(scene_engine.validate(bad)) >= 3


def test_all_scenes_paint():
    for name in scene_painter.SCENES:
        img = Image.new("RGBA", (360, 640), (0, 0, 0, 255))
        gy = scene_painter.paint_back(img, name, 1.0, (0.03, 0.0, 1.1))
        scene_painter.paint_front(img, name, 1.0, (0.03, 0.0, 1.1))
        assert 0 < gy < 640


def test_parallax_depths():
    near = layers.layer_offset(1.0, 0.1, 0, 1000, 500)[0]
    far = layers.layer_offset(0.25, 0.1, 0, 1000, 500)[0]
    assert near == -100 and far == -25  # near sheets move more


def test_anatomy_ratios_locked():
    p = puppet.PROPORTIONS
    assert abs(p["thigh"] + p["shin"] - p["leg"]) < 1e-9
    assert p["head"] + p["torso"] + p["leg"] <= 1.0
    assert p["limb_w"] <= 0.05 and p["hand"] <= 0.1
    # fingered hand: skin pixels must reach well beyond the palm disc
    char = puppet.Character()
    img = Image.new("RGB", (400, 400), (255, 255, 255))
    from PIL import ImageDraw
    char._hand(ImageDraw.Draw(img), 200, 200, 0, 40, 1)
    skin = [(x, y) for y in range(400) for x in range(400)
            if img.getpixel((x, y)) == char.skin]
    reach = max(y for _x, y in skin) - 200
    assert reach > 40 * 0.62 * 1.6, "fingers must extend past the palm"
    spread = max(x for x, _y in skin) - min(x for x, _y in skin)
    assert spread > 40, "fingers must spread, not one blob"


def test_render_both_formats_with_qa():
    with tempfile.TemporaryDirectory() as tmp:
        v = scene_engine.render(SPEC, os.path.join(tmp, "v.mp4"),
                                "vertical", fps=12, size=(270, 480))
        l = scene_engine.render(SPEC, os.path.join(tmp, "l.mp4"),
                                "landscape", fps=12, size=(480, 270))
        for rep in (v, l):
            assert os.path.getsize(rep["path"]) > 5000
            assert rep["qa_ok"], rep["qa"]
            assert any("QA PASS" in line for line in rep["qa"])


def test_example_spec_valid():
    path = os.path.join(os.path.dirname(__file__), "..",
                        "examples", "scene-list.json")
    with open(path, encoding="utf-8") as fh:
        assert scene_engine.validate(json.load(fh)) == []


if __name__ == "__main__":
    test_validate(); test_all_scenes_paint(); test_parallax_depths()
    test_anatomy_ratios_locked(); test_example_spec_valid()
    test_render_both_formats_with_qa()
    print("scene engine tests pass")
