"""Subtitle rendering with correct complex-script shaping.

RULE (locked): the subtitle language follows the song language.
  Bengali song -> Bengali subtitles (Galada handwritten)
  Hindi song   -> Hindi subtitles (Kalam handwritten, Devanagari)
  English song -> English subtitles (New York Large Medium, the owner's font)
Never force one language for every song. The user may override the script
(e.g. Hindi lyrics in Bengali letters) only when they explicitly ask.

Subtitles are rendered as transparent PNGs with PIL + RAQM shaping so
Bengali/Devanagari conjuncts never break. NEVER use ffmpeg drawtext for
Bengali or Devanagari: it breaks conjuncts.

Usage:
    from subtitles import render_subtitle, detect_script
    png = render_subtitle("My dear friend, come back to me", width=1280)
    png.save("sub_01.png")
"""

import os

from PIL import Image, ImageDraw, ImageFont, features

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")

FONTS = {
    "bengali": "Galada-Regular.ttf",        # handwritten Bengali
    "bengali_bold": "HindSiliguri-Bold.ttf",
    "devanagari": "Kalam-Bold.ttf",          # handwritten Hindi
    "latin": "NewYorkLarge-Medium.ttf",      # owner's chosen English font
}

YELLOW = (255, 217, 59, 255)   # studio lyric yellow
WHITE = (255, 255, 255, 255)


def detect_script(text: str) -> str:
    """Return 'bengali', 'devanagari' or 'latin' from the text itself."""
    counts = {"bengali": 0, "devanagari": 0, "latin": 0}
    for ch in text:
        o = ord(ch)
        if 0x0980 <= o <= 0x09FF:
            counts["bengali"] += 1
        elif 0x0900 <= o <= 0x097F:
            counts["devanagari"] += 1
        elif ch.isalpha():
            counts["latin"] += 1
    return max(counts, key=counts.get)


def _font(script: str, size: int) -> ImageFont.FreeTypeFont:
    path = os.path.join(FONT_DIR, FONTS[script])
    layout = ImageFont.Layout.RAQM if features.check("raqm") else ImageFont.Layout.BASIC
    return ImageFont.truetype(path, size, layout_engine=layout)


def render_subtitle(text, width=1280, size=54, fill=YELLOW, stroke_width=3,
                    script=None, pad=28):
    """Render one lyric line as a transparent RGBA image, width x auto height.

    Auto-shrinks the font until the line fits with padding on both sides,
    so subtitles are never cut off at the frame edge.
    """
    script = script or detect_script(text)
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    while size > 18:
        font = _font(script, size)
        box = probe.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
        if box[2] - box[0] <= width - 2 * pad:
            break
        size -= 2
    font = _font(script, size)
    box = probe.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    if box[2] - box[0] > width - 2 * pad:
        # Extremely long line: render wide, then scale down to fit exactly.
        wide = render_subtitle(text, width=(box[2] - box[0]) + 2 * pad,
                               size=size, fill=fill,
                               stroke_width=stroke_width, script=script,
                               pad=pad)
        scale = width / wide.width
        return wide.resize((width, max(1, int(wide.height * scale))),
                           Image.LANCZOS)
    height = (box[3] - box[1]) + 2 * pad
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = (width - (box[2] - box[0])) // 2 - box[0]
    y = pad - box[1]
    d.text((x, y), text, font=font, fill=fill,
           stroke_width=stroke_width, stroke_fill=(0, 0, 0, 255))
    return img
