"""Declarative scene engine (v4.6) — write a scene list, get a video.

Claude no longer writes a renderer per video. It writes a SMALL spec
(JSON or dict): characters once, then scenes with type/duration/caption/
actions. This engine renders layered parallax backgrounds, consistent
characters, captions, camera moves, transitions — vertical AND
landscape from the same spec, 30 or 60 fps — then runs QA automatically
and prints the report. Never deliver without that report.

Spec shape (full guide: references/layered-scene.md):
    {
      "title": "Morning",
      "characters": {"ari": {"preset": "folk_boy"},
                     "nila": {"shirt": [240,120,160], "hair_style": "long"}},
      "scenes": [
        {"scene": "room", "dur": 3, "caption": "Good morning!",
         "camera": {"zoom": [1.0, 1.15]},
         "cast": [{"who": "ari", "x": 0.4, "action": "wave",
                   "expr": "smile"}]},
        {"scene": "field", "dur": 4, "caption": "Let us go",
         "particles": "petals",
         "cast": [{"who": "ari", "from": 0.15, "to": 0.6,
                   "action": "walk", "expr": "laugh"}]}
      ]
    }

CLI:
    python scene_engine.py spec.json --format both --fps 30 \
        --audio song.mp3 --out-prefix video
    python scene_engine.py spec.json --test-frame frame.png
"""
import argparse
import json
import math
import os
import subprocess
import sys

from PIL import Image

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import layers
import qa_check
import scene_painter
import subtitles
from easing import ease_in_out_cubic, lerp
from particles import ParticleField
from presets import get_preset
from puppet import Character
from render_fast import FramePipe

FORMATS = {"vertical": (720, 1280), "landscape": (1280, 720)}
ACTIONS = ("idle", "walk", "run", "wave", "hold", "sit", "jump", "dance")
OVERSCAN = 1.25          # draw bigger, crop: zoom/pan never show edges
TRANSITION = 0.35        # seconds of crossfade between scenes


# ---------------------------------------------------------------- spec --
def validate(spec):
    """Return list of spec problems (empty = renderable)."""
    problems = []
    if not spec.get("scenes"):
        problems.append("spec has no scenes")
    cast_names = set(spec.get("characters", {}))
    for i, sc in enumerate(spec.get("scenes", [])):
        if sc.get("scene", "field") not in scene_painter.SCENES:
            problems.append(f"scene {i}: unknown scene {sc.get('scene')!r} "
                            f"(choose {scene_painter.SCENES})")
        if float(sc.get("dur", 0)) <= 0:
            problems.append(f"scene {i}: dur must be > 0")
        for c in sc.get("cast", []):
            if c.get("who") not in cast_names:
                problems.append(f"scene {i}: unknown character {c.get('who')!r}")
            if c.get("action", "idle") not in ACTIONS:
                problems.append(f"scene {i}: unknown action {c.get('action')!r}")
            h = float(c.get("height", 0.52))
            if h > 1.6:
                problems.append(f"scene {i}: character height {h} > 1.6 "
                                "(close-up limit; proportions stay locked)")
            for key in ("x", "from", "to"):
                if key in c and not (-0.25 <= float(c[key]) <= 1.25):
                    problems.append(f"scene {i}: {key}={c[key]} far out of frame")
    return problems


def build_cast(spec):
    """Character library: define once, identical in every scene."""
    cast = {}
    for name, cfg in spec.get("characters", {}).items():
        cfg = dict(cfg or {})
        preset = cfg.pop("preset", None)
        char = get_preset(preset) if preset else Character()
        for key, val in cfg.items():
            if key in ("skin", "hair", "shirt", "pants"):
                val = tuple(val)
            setattr(char, key, val)
        cast[name] = char
    return cast


def total_duration(spec):
    return sum(float(sc["dur"]) for sc in spec["scenes"])


# -------------------------------------------------------------- frames --
def _pose(action, t, phase):
    if action == "walk":
        return Character.walk_pose(phase)
    if action == "run":
        return Character.run_pose(phase)
    if action == "wave":
        return Character.wave_pose(t)
    if action == "hold":
        return Character.hold_pose()
    if action == "sit":
        return Character.sit_pose(t)
    if action == "dance":
        pose = Character.idle_pose(t)
        pose["arm_l"] = 120 + 30 * math.sin(t * 6)
        pose["arm_r"] = 120 + 30 * math.cos(t * 6)
        pose["bob"] = abs(math.sin(t * 6)) * 0.03
        return pose
    return Character.idle_pose(t)


_caption_cache = {}


def _caption_img(text, width):
    key = (text, width)
    if key not in _caption_cache:
        _caption_cache[key] = subtitles.render_subtitle(
            text, width=int(width * 0.94), size=max(30, width // 17))
    return _caption_cache[key]


def render_frame(spec, cast, scene_idx, t_scene, t_global, width, height):
    """One frame of one scene (before transition blending)."""
    sc = spec["scenes"][scene_idx]
    dur = float(sc["dur"])
    t01 = min(1.0, t_scene / dur) if dur else 1.0
    cam = layers.camera_at(sc.get("camera"), t01)
    W, H = int(width * OVERSCAN), int(height * OVERSCAN)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    ground_y = scene_painter.paint_back(
        img, sc.get("scene", "field"), t_global, cam)
    # characters, back-to-front by height (smaller = farther)
    for c in sorted(sc.get("cast", []),
                    key=lambda c: float(c.get("height", 0.52))):
        char = cast[c["who"]]
        action = c.get("action", "idle")
        x0 = float(c.get("from", c.get("x", 0.5)))
        x1 = float(c.get("to", c.get("x", x0)))
        move_p = ease_in_out_cubic(t01) if action in ("walk", "run") else t01
        x_frac = lerp(x0, x1, move_p)
        facing = c.get("facing", 1 if x1 >= x0 else -1)
        char_h = float(c.get("height", 0.52)) * H
        speed = 2.2 if action == "run" else 1.4
        phase = (t_global * speed) % 1.0
        pose = _pose(action, t_global, phase)
        lift = 0.0
        if action == "jump":
            lift = abs(math.sin(t_global * 3.2)) * H * 0.06
        cx = (0.5 + (x_frac - 0.5) / OVERSCAN) * W
        gy = ground_y + float(c.get("ground", 0.0)) * H - lift
        if action == "sit":
            gy -= char_h * 0.20       # hips rest on an implied seat
        char.draw(img, cx, gy, char_h, pose, facing=facing,
                  expression=c.get("expr", "smile"), t=t_global)
    scene_painter.paint_front(img, sc.get("scene", "field"), t_global, cam)
    if sc.get("particles"):
        field = ParticleField(sc["particles"], W, H, count=55,
                              seed=scene_idx + 3)
        img.alpha_composite(field.render(t_global))
    # crop overscan (camera pan shifts the window, zoom shrinks it)
    zoom = max(1.0, min(OVERSCAN, cam[2]))
    cw, ch = int(W / zoom), int(H / zoom)
    cx = W / 2 + cam[0] * width * 0.35
    cy = H / 2 + cam[1] * height * 0.35
    x0 = max(0, min(W - cw, int(cx - cw / 2)))
    y0 = max(0, min(H - ch, int(cy - ch / 2)))
    frame = img.crop((x0, y0, x0 + cw, y0 + ch)).resize(
        (width, height), Image.BILINEAR)
    caption = sc.get("caption")
    if caption:
        cap = _caption_img(caption, width)
        # caption rises in over the first 0.4 s, settles, never pops
        rise = ease_in_out_cubic(min(1.0, t_scene / 0.4))
        y = int(height - cap.height - height * 0.045
                + (1 - rise) * height * 0.03)
        frame.alpha_composite(cap, ((width - cap.width) // 2, y))
    return frame.convert("RGB")


def frame_at(spec, cast, t, width, height):
    """Frame at global time t, with crossfade into the next scene."""
    starts, acc = [], 0.0
    for sc in spec["scenes"]:
        starts.append(acc)
        acc += float(sc["dur"])
    t = min(t, acc - 1e-4)
    idx = max(i for i, s in enumerate(starts) if s <= t)
    local = t - starts[idx]
    frame = render_frame(spec, cast, idx, local, t, width, height)
    dur = float(spec["scenes"][idx]["dur"])
    if idx + 1 < len(starts) and local > dur - TRANSITION:
        p = (local - (dur - TRANSITION)) / TRANSITION
        nxt = render_frame(spec, cast, idx + 1, local - dur + TRANSITION,
                           t, width, height)
        frame = Image.blend(frame, nxt, ease_in_out_cubic(p))
    return frame


# -------------------------------------------------------------- render --
def _mux(silent_video, audio, out, duration):
    if audio:
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", silent_video,
               "-i", audio, "-map", "0:v", "-map", "1:a",
               "-c:v", "copy", "-c:a", "aac", "-t", str(duration), out]
    else:  # silent AAC track so players/QA see a complete file
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", silent_video,
               "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
               "-map", "0:v", "-map", "1:a", "-c:v", "copy",
               "-c:a", "aac", "-t", str(duration), out]
    subprocess.run(cmd, check=True)


def qa_report(spec, video, audio, width, height):
    """Automatic QA: file checks + spec checks. Returns (ok, lines)."""
    lines, problems = [], []
    problems += validate(spec)
    # caption overflow: rendered caption must fit with margin
    for i, sc in enumerate(spec["scenes"]):
        if sc.get("caption"):
            cap = _caption_img(sc["caption"], width)
            if cap.width > width:
                problems.append(f"scene {i}: caption wider than frame")
    # character out of frame (resting positions; walk-through allowed)
    for i, sc in enumerate(spec["scenes"]):
        for c in sc.get("cast", []):
            if "from" not in c and not (0.02 <= float(c.get("x", 0.5)) <= 0.98):
                problems.append(f"scene {i}: {c['who']} rests out of frame")
    file_problems = qa_check.check(video, song=audio, width=width,
                                   height=height, max_freeze=2.0)
    if not audio:  # silent placeholder track is expected, not a failure
        file_problems = [p for p in file_problems if "no audio" not in p]
    problems += file_problems
    dur = qa_check.duration(video)
    lines.append(f"duration {dur:.2f}s (spec {total_duration(spec):.2f}s), "
                 f"{width}x{height}")
    if problems:
        lines.append("QA FAIL:")
        lines += [f" - {p}" for p in problems]
    else:
        lines.append("QA PASS: captions fit, cast in frame, no frozen "
                     "stretch, duration/resolution/audio correct")
    return (not problems), lines


def render(spec, out, fmt="vertical", fps=30, audio=None, size=None,
           run_qa=True):
    """Render one format. Returns dict with path + QA report lines."""
    problems = validate(spec)
    if problems:
        raise ValueError("invalid scene list: " + "; ".join(problems))
    width, height = size or FORMATS[fmt]
    cast = build_cast(spec)
    duration = total_duration(spec)
    silent = out + ".silent.mp4"
    pipe = FramePipe(silent, width, height, fps=fps)
    try:
        for f in range(int(duration * fps)):
            pipe.write(frame_at(spec, cast, f / fps, width, height))
    finally:
        pipe.close()
    _mux(silent, audio, out, duration)
    os.remove(silent)
    report = {"path": out, "format": fmt, "fps": fps,
              "width": width, "height": height, "duration": duration}
    if run_qa:
        ok, lines = qa_report(spec, out, audio, width, height)
        report["qa_ok"], report["qa"] = ok, lines
        print(f"[{fmt} {fps}fps] " + "\n".join(lines))
    return report


def render_both(spec, out_prefix, fps=30, audio=None):
    """Same scene list -> vertical + landscape. Returns [report, report]."""
    return [render(spec, f"{out_prefix}-vertical.mp4", "vertical", fps, audio),
            render(spec, f"{out_prefix}-landscape.mp4", "landscape", fps, audio)]


def test_frame(spec, out_png, fmt="vertical", at=1.0):
    """One still for self-review BEFORE the full render (mandatory)."""
    width, height = FORMATS[fmt]
    frame_at(spec, build_cast(spec), at, width, height).save(out_png)
    return out_png


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Render a scene list to video")
    ap.add_argument("spec", help="scene list JSON file")
    ap.add_argument("--format", choices=["vertical", "landscape", "both"],
                    default="both")
    ap.add_argument("--fps", type=int, choices=[30, 60], default=30)
    ap.add_argument("--audio", help="song/voice file to mux")
    ap.add_argument("--out-prefix", default="video")
    ap.add_argument("--test-frame", help="write one PNG still and exit")
    args = ap.parse_args()
    with open(args.spec, encoding="utf-8") as fh:
        spec = json.load(fh)
    if args.test_frame:
        print("test frame:", test_frame(spec, args.test_frame))
        sys.exit(0)
    if args.format == "both":
        reports = render_both(spec, args.out_prefix, args.fps, args.audio)
    else:
        reports = [render(spec, f"{args.out_prefix}-{args.format}.mp4",
                          args.format, args.fps, args.audio)]
    sys.exit(0 if all(r.get("qa_ok", True) for r in reports) else 1)
