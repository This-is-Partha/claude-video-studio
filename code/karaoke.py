"""Karaoke subtitles (v4.1): lyric line fills with color word by word,
so viewers can sing along. render_karaoke_line(words, t, width)."""
import os
from PIL import Image, ImageDraw, ImageFont

try:
    from subtitles import detect_script, FONTS, FONT_DIR
except ImportError:
    from .subtitles import detect_script, FONTS, FONT_DIR


def _font(text, size):
    return ImageFont.truetype(
        os.path.join(FONT_DIR, FONTS[detect_script(text)]), size)


def render_karaoke_line(words, t, width=1280, size=56,
                        sung=(255, 217, 59), unsung=(255, 255, 255)):
    text = " ".join(w["word"] for w in words)
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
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
        ww = probe.textbbox((0, 0), w["word"], font=font)[2]
        if t >= w["end"]:
            frac = 1.0
        elif t <= w["start"]:
            frac = 0.0
        else:
            frac = (t - w["start"]) / max(w["end"] - w["start"], 0.01)
        # unsung base, then sung portion clipped by a mask
        d.text((x, y), w["word"], font=font, anchor="lm", fill=unsung,
               stroke_width=3, stroke_fill=(0, 0, 0))
        if frac > 0:
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            ld.text((x, y), w["word"], font=font, anchor="lm", fill=sung,
                    stroke_width=3, stroke_fill=(0, 0, 0))
            clip = Image.new("L", img.size, 0)
            ImageDraw.Draw(clip).rectangle(
                [x, 0, x + ww * frac, height], fill=255)
            img.paste(layer, (0, 0), clip)
            d = ImageDraw.Draw(img)
        x += ww + space
    return img
