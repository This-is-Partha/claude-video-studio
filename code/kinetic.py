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


def glass_panel(frame, box, radius=28, blur=18, tint=(255, 255, 255, 46),
                edge=(255, 255, 255, 120)):
    """Frosted-glass panel over `box` (x0,y0,x1,y1) on an RGB/RGBA frame.

    Blurs what is behind the panel, adds a translucent white tint and a
    light edge — the premium glass look. Use with judgment: titles, hook
    lines and captions over busy backgrounds, not on every line.
    """
    from PIL import ImageFilter
    img = frame.convert("RGBA")
    x0, y0, x1, y1 = [int(v) for v in box]
    region = img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(blur))
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, x1 - x0 - 1, y1 - y0 - 1], radius=radius, fill=255)
    img.paste(region, (x0, y0), mask)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=tint,
                        outline=edge, width=2)
    return Image.alpha_composite(img, overlay)


def render_glass_caption(words, t, frame, y=None, width=1280):
    """Kinetic caption inside a glass panel, composited on `frame`."""
    line = render_kinetic_line(words, t, width=width)
    fw, fh = frame.size
    y = y if y is not None else fh - line.height - 60
    pad_x, pad_y = 40, 14
    bbox = line.getbbox() or (0, 0, width, line.height)
    text_w = min(bbox[2] - bbox[0] + 2 * pad_x, fw - 40)
    x0 = (fw - text_w) // 2
    box = (x0, y - pad_y, fw - x0, y + line.height + pad_y)
    out = glass_panel(frame, box)
    out.alpha_composite(line, ((fw - width) // 2, y))
    return out
