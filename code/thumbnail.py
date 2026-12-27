"""Auto thumbnail (v4.1): pick the sharpest, most colorful frame and
stamp a bold title on it. make_thumbnail(video, title, out)."""
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

try:
    from subtitles import detect_script, FONTS, FONT_DIR
except ImportError:
    from .subtitles import detect_script, FONTS, FONT_DIR


def _score(im):
    small = im.resize((80, 45)).convert("RGB")
    px = list(small.getdata())
    sat = sum(max(p) - min(p) for p in px) / len(px)
    bright = sum(sum(p) / 3 for p in px) / len(px)
    return sat - abs(bright - 140) * 0.3


def make_thumbnail(video, title, out="thumbnail.png", candidates=12):
    dur = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", video], capture_output=True, text=True,
        check=True).stdout.strip())
    best, best_score = None, -1e9
    with tempfile.TemporaryDirectory() as td:
        for i in range(candidates):
            t = dur * (i + 0.5) / candidates
            p = os.path.join(td, f"{i}.png")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t),
                            "-i", video, "-frames:v", "1", p], check=True)
            im = Image.open(p).convert("RGB")
            s = _score(im)
            if s > best_score:
                best, best_score = im.copy(), s
    im = best.resize((1280, 720))
    d = ImageDraw.Draw(im)
    size = 92
    font_path = os.path.join(FONT_DIR, FONTS[detect_script(title)])
    while size > 36:
        font = ImageFont.truetype(font_path, size)
        if d.textbbox((0, 0), title, font=font)[2] <= 1180:
            break
        size -= 6
    d.rectangle([0, 720 - size * 2, 1280, 720], fill=(0, 0, 0))
    d.text((640, 720 - size), title, font=font, anchor="mm",
           fill=(255, 217, 59), stroke_width=3, stroke_fill=(0, 0, 0))
    im.save(out)
    return out
