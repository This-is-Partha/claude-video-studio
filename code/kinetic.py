"""Kinetic captions (v4.0): word-by-word subtitle frames where the word
being sung pops (scale + highlight color) on the beat.

render_kinetic_line(words, t, width) -> RGBA frame for time t.
words: [{word, start, end}] from code/transcribe.py or line timing split.
"""
from PIL import Image, ImageDraw, ImageFont

try:
    from subtitles import detect_script, FONTS, FONT_DIR
except ImportError:
    from .subtitles import detect_script, FONTS, FONT_DIR
import os


def _font(text, size):
    script = detect_script(text)
    return ImageFont.truetype(os.path.join(FONT_DIR, FONTS[script]), size)


def render_kinetic_line(words, t, width=1280, size=54,
                        base=(255, 255, 255), highlight=(255, 217, 59)):
    text = " ".join(w["word"] for w in words)
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    # shrink to fit
    while size > 20:
        font = _font(text, size)
        if probe.textbbox((0, 0), text, font=font)[2] <= width - 80:
            break
        size -= 4
    font = _font(text, size)
    height = int(size * 2.2)
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    total = probe.textbbox((0, 0), text, font=font)[2]
    x = (width - total) // 2
    y = height // 2
    space = probe.textbbox((0, 0), " ", font=font)[2]
    for w in words:
        active = w["start"] <= t < w["end"]
        # pop scale: biggest right at word start, settles after
        pop = 1.0
        if active:
            age = t - w["start"]
            pop = 1.0 + 0.28 * max(0.0, 1.0 - age / 0.18)
        wf = _font(w["word"], int(size * pop)) if pop != 1.0 else font
        ww = probe.textbbox((0, 0), w["word"], font=font)[2]
        d.text((x + ww // 2, y), w["word"], font=wf, anchor="mm",
               fill=highlight if active else base,
               stroke_width=3, stroke_fill=(0, 0, 0))
        x += ww + space
    return img
