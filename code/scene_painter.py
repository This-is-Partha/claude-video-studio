"""Ready scene library (v4.6): layered flat-cartoon backgrounds in PIL.

paint_back(img, scene, t, cam) draws sky/far/mid/ground sheets with
parallax; the engine then draws characters; paint_front(...) adds the
foreground sheet (grass blades, window frame, leaves) over their feet.
Far sheets are distance-blurred. Everything drifts/sways with t: no
sheet is ever perfectly still.

Scenes: room, balcony, forest, river, city, dining, rooftop, farm,
rain, night, field, beach. Unknown names fall back to "field" so a
typo degrades gracefully instead of crashing a render.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

try:
    from layers import DEPTHS, layer_offset
except ImportError:
    from .layers import DEPTHS, layer_offset

_grad_cache = {}

SCENES = ("room", "balcony", "forest", "river", "city", "dining",
          "rooftop", "farm", "rain", "night", "field", "beach")

# Ground line (fraction of height) where character feet rest, per scene.
GROUND_Y = {"room": 0.88, "balcony": 0.9, "forest": 0.86, "river": 0.84,
            "city": 0.88, "dining": 0.9, "rooftop": 0.82, "farm": 0.86,
            "rain": 0.88, "night": 0.86, "field": 0.85, "beach": 0.84}


def _rng(scene):
    return random.Random(hash(scene) & 0xFFFF)


def _vgrad(img, top, bottom, y0=0, y1=None):
    """Vertical gradient via a 1px strip resized (fast, no per-line loop)."""
    w, h = img.size
    y1 = h if y1 is None else y1
    strip = Image.new("RGB", (1, 64))
    for i in range(64):
        p = i / 63
        strip.putpixel((0, i), tuple(int(top[c] + (bottom[c] - top[c]) * p)
                                     for c in range(3)))
    key = (top, bottom, w, y1 - y0)
    if key not in _grad_cache:
        _grad_cache[key] = strip.resize((w, max(1, y1 - y0)))
    img.paste(_grad_cache[key], (0, y0))


def _clouds(d, W, H, t, ox, oy, color=(255, 255, 255), n=5, seed=1):
    rng = random.Random(seed)
    for i in range(n):
        cx = ((rng.random() + t * 0.008 * (1 + i * 0.3)) % 1.25 - 0.12) * W + ox
        cy = (0.06 + rng.random() * 0.2) * H + oy
        r = W * (0.035 + rng.random() * 0.03)
        for dx, dy, rr in ((-1.2, 0.15, 0.7), (0, 0, 1.0), (1.2, 0.15, 0.75)):
            d.ellipse([cx + dx * r - rr * r, cy + dy * r - rr * r * 0.55,
                       cx + dx * r + rr * r, cy + dy * r + rr * r * 0.55],
                      fill=color)


def _sun(d, W, H, ox, oy, moon=False):
    cx, cy, r = W * 0.8 + ox, H * 0.16 + oy, W * 0.055
    if moon:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(245, 240, 210))
        d.ellipse([cx - r * 0.25, cy - r * 1.05, cx + r * 1.15, cy + r * 0.8],
                  fill=(24, 30, 66))
    else:
        for rr, col in ((2.2, (255, 226, 140)), (1.5, (255, 214, 100)),
                        (1.0, (255, 196, 64))):
            d.ellipse([cx - r * rr, cy - r * rr, cx + r * rr, cy + r * rr],
                      fill=col)


def _hills(d, W, H, base, color, ox, oy, amp=0.05, seed=2):
    rng = random.Random(seed)
    pts = [(-W * 0.1, H)]
    for i in range(9):
        x = -W * 0.1 + i * W * 0.15 + ox
        y = base * H - abs(math.sin(i * 1.7 + rng.random())) * amp * H + oy
        pts.append((x, y))
    pts.append((W * 1.1, H))
    d.polygon(pts, fill=color)


def _tree(d, x, ground, h, t, sway=1.0, dark=False):
    trunk = (96, 64, 40) if not dark else (50, 40, 34)
    leaf = (52, 140, 70) if not dark else (26, 70, 44)
    d.polygon([(x - h * 0.03, ground), (x + h * 0.03, ground),
               (x + h * 0.015, ground - h * 0.45),
               (x - h * 0.015, ground - h * 0.45)], fill=trunk)
    dx = math.sin(t * 1.3 + x * 0.01) * h * 0.012 * sway
    for ox, oy, r in ((0, -0.72, 0.30), (-0.2, -0.55, 0.22), (0.2, -0.55, 0.22)):
        d.ellipse([x + dx + (ox - r) * h, ground + (oy - r) * h,
                   x + dx + (ox + r) * h, ground + (oy + r) * h], fill=leaf)


def _house(d, x, ground, w, h, wall, roof):
    d.rectangle([x, ground - h, x + w, ground], fill=wall)
    d.polygon([(x - w * 0.08, ground - h), (x + w * 1.08, ground - h),
               (x + w / 2, ground - h * 1.45)], fill=roof)
    d.rectangle([x + w * 0.4, ground - h * 0.55, x + w * 0.62, ground],
                fill=(90, 60, 40))
    d.rectangle([x + w * 0.12, ground - h * 0.8, x + w * 0.3, ground - h * 0.55],
                fill=(255, 240, 180))


def _blurred(img, draw_fn, radius):
    # draw far sheet at quarter size, blur cheap, upscale soft = distance
    small = Image.new("RGBA", (max(2, img.width // 4), max(2, img.height // 4)),
                      (0, 0, 0, 0))
    scaled = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(scaled))
    small = scaled.resize(small.size)
    if radius > 0:
        small = small.filter(ImageFilter.GaussianBlur(max(1.0, radius / 4)))
    img.alpha_composite(small.resize(img.size))


def paint_back(img, scene, t, cam=(0.0, 0.0, 1.0)):
    """Draw sky..ground sheets. Returns ground_y in pixels."""
    scene = scene if scene in SCENES else "field"
    W, H = img.size
    cam_x, cam_y, _zoom = cam
    off = {k: layer_offset(v, cam_x, cam_y, W, H) for k, v in DEPTHS.items()}
    gy = GROUND_Y[scene] * H
    d = ImageDraw.Draw(img)
    blur = max(1.0, W * 0.0022)

    if scene in ("room", "dining"):
        _vgrad(img, (250, 232, 205), (238, 205, 165), 0, int(gy))
        d.rectangle([0, gy, W, H], fill=(170, 120, 80))          # floor
        for i in range(6):                                        # floor boards
            y = gy + (H - gy) * i / 6
            d.line([(0, y), (W, y)], fill=(150, 102, 66), width=2)
        ox, oy = off["mid"]
        # window with moving sky
        wx, wy, ww, wh = W * 0.62 + ox, H * 0.1 + oy, W * 0.3, H * 0.42
        d.rectangle([wx, wy, wx + ww, wy + wh], fill=(170, 215, 245),
                    outline=(120, 85, 55), width=max(3, W // 160))
        _clouds(d, W, H, t, ox - W * 0.35, oy - H * 0.02, n=2, seed=7)
        d.line([(wx + ww / 2, wy), (wx + ww / 2, wy + wh)],
               fill=(120, 85, 55), width=max(2, W // 220))
        # picture frame + lamp glow that breathes
        d.rectangle([W * 0.08 + ox, H * 0.14 + oy, W * 0.3 + ox, H * 0.4 + oy],
                    fill=(190, 220, 190), outline=(120, 85, 55),
                    width=max(3, W // 180))
        # mini landscape clipped INSIDE the picture frame
        fx0, fy0, fx1, fy1 = (int(W * 0.08 + ox), int(H * 0.14 + oy),
                              int(W * 0.3 + ox), int(H * 0.4 + oy))
        pic = Image.new("RGBA", (max(2, fx1 - fx0), max(2, fy1 - fy0)),
                        (190, 220, 190, 255))
        pd = ImageDraw.Draw(pic)
        pw, ph = pic.size
        pd.ellipse([-pw * 0.3, ph * 0.45, pw * 0.65, ph * 1.1], fill=(110, 180, 110))
        pd.ellipse([pw * 0.35, ph * 0.55, pw * 1.3, ph * 1.1], fill=(90, 165, 95))
        pd.ellipse([pw * 0.68, ph * 0.08, pw * 0.88, ph * 0.28], fill=(255, 210, 90))
        img.paste(pic, (fx0, fy0))
        d.rectangle([fx0, fy0, fx1, fy1], outline=(120, 85, 55),
                    width=max(3, W // 180))
        glow = 0.5 + 0.5 * math.sin(t * 2.0)
        lx = W * 0.45 + ox
        d.line([(lx, 0), (lx, H * 0.16)], fill=(90, 70, 50), width=3)
        d.polygon([(lx - W * 0.05, H * 0.24), (lx + W * 0.05, H * 0.24),
                   (lx + W * 0.025, H * 0.15), (lx - W * 0.025, H * 0.15)],
                  fill=(255, int(205 + 30 * glow), 120))
        if scene == "dining":
            tx, tw = W * 0.52 + off["ground"][0], W * 0.44
            d.rectangle([tx, gy - H * 0.16, tx + tw, gy - H * 0.13],
                        fill=(140, 95, 60))
            for sgn in (0.05, 0.9):
                d.rectangle([tx + tw * sgn, gy - H * 0.13,
                             tx + tw * sgn + W * 0.015, gy], fill=(115, 75, 45))
            for i in range(3):                                    # plates + steam
                px = tx + tw * (0.2 + 0.3 * i)
                d.ellipse([px - W * 0.035, gy - H * 0.175,
                           px + W * 0.035, gy - H * 0.15], fill=(250, 250, 245))
                sx = px + math.sin(t * 2.4 + i * 2) * W * 0.006
                d.arc([sx - W * 0.012, gy - H * 0.24, sx + W * 0.012,
                       gy - H * 0.18], 200, 340, fill=(255, 255, 255), width=2)
        return gy

    # ---- outdoor scenes share sky handling ------------------------------
    night = scene == "night"
    rain = scene == "rain"
    if night:
        _vgrad(img, (16, 22, 54), (44, 52, 96), 0, int(gy))
    elif rain:
        _vgrad(img, (120, 135, 155), (175, 190, 205), 0, int(gy))
    elif scene in ("balcony", "rooftop", "city"):
        _vgrad(img, (255, 190, 130), (255, 226, 180), 0, int(gy))  # golden hour
    else:
        _vgrad(img, (120, 195, 245), (205, 238, 255), 0, int(gy))
    ox, oy = off["sky"]
    _sun(d, W, H, ox, oy, moon=night)
    _clouds(d, W, H, t, ox, oy,
            color=(200, 205, 215) if rain else (255, 255, 255),
            n=7 if rain else 5, seed=3)

    fox, foy = off["far"]
    mox, moy = off["mid"]
    gox, goy = off["ground"]

    if scene in ("field", "farm", "night", "rain", "forest"):
        _blurred(img, lambda fd: _hills(fd, W, H, gy / H - 0.1,
                                        (90, 160, 100) if not night else (30, 60, 60),
                                        fox, foy, amp=0.09, seed=4), blur)
        _hills(d, W, H, gy / H - 0.02,
               (70, 165, 80) if not night else (24, 66, 52), mox, moy,
               amp=0.05, seed=5)
        d.rectangle([0, gy, W, H], fill=(86, 180, 84) if not night
                    else (20, 58, 46))
        if scene == "forest":
            for i, fx in enumerate((0.06, 0.2, 0.82, 0.95)):
                _tree(d, fx * W + mox, gy + H * 0.02, H * (0.5 + 0.08 * (i % 2)),
                      t, dark=night)
        if scene == "farm":
            _house(d, W * 0.68 + mox, gy, W * 0.24, H * 0.2,
                   (200, 90, 70), (140, 60, 50))
            for i in range(7):                                    # fence
                x = W * (0.04 + i * 0.07) + gox
                d.rectangle([x, gy - H * 0.07, x + W * 0.012, gy + H * 0.01],
                            fill=(150, 110, 70))
            d.line([(W * 0.03 + gox, gy - H * 0.05),
                    (W * 0.48 + gox, gy - H * 0.05)],
                   fill=(150, 110, 70), width=max(2, H // 160))
            for i in range(26):                                   # crop rows sway
                x = W * (0.05 + 0.035 * i) + gox
                sway = math.sin(t * 1.8 + i) * W * 0.004
                d.line([(x, H * 0.97), (x + sway, H * 0.9)],
                       fill=(60, 150, 60), width=max(2, W // 320))
        if scene == "rain":
            for i in range(5):                                    # puddles ripple
                px = W * (0.12 + 0.18 * i) + gox
                r = W * 0.03 * (0.7 + 0.3 * math.sin(t * 3 + i * 2))
                d.ellipse([px - r, gy + H * 0.05, px + r, gy + H * 0.075],
                          outline=(210, 230, 250), width=2)
    elif scene == "river":
        _blurred(img, lambda fd: _hills(fd, W, H, gy / H - 0.16,
                                        (100, 170, 120), fox, foy, amp=0.1,
                                        seed=6), blur)
        for i, fx in enumerate((0.08, 0.88)):
            _tree(d, fx * W + mox, gy - H * 0.06, H * 0.42, t)
        d.rectangle([0, gy - H * 0.08, W, H], fill=(70, 165, 215))  # water
        for i in range(14):                                       # sparkle flow
            y = gy - H * 0.05 + (i % 5) * H * 0.028
            x = ((i * 0.173 + t * 0.03) % 1.1 - 0.05) * W
            d.line([(x, y), (x + W * 0.045, y)], fill=(200, 240, 255),
                   width=max(2, H // 200))
        d.polygon([(0, H), (0, gy + H * 0.06), (W * 0.3, H)], fill=(110, 185, 95))
        d.rectangle([0, gy, W, H], fill=(120, 190, 100))  # near bank under feet
        d.rectangle([0, gy, W, gy + H * 0.012], fill=(235, 220, 170))
    elif scene == "beach":
        d.rectangle([0, gy - H * 0.22, W, gy], fill=(60, 175, 220))
        for i in range(3):                                        # waves roll in
            y = gy - H * 0.2 + ((t * 0.05 + i / 3) % 1) * H * 0.2
            d.arc([-W * 0.1, y - H * 0.03, W * 1.1, y + H * 0.03], 0, 180,
                  fill=(235, 250, 255), width=max(2, H // 160))
        d.rectangle([0, gy, W, H], fill=(246, 224, 170))
        _tree(d, W * 0.9 + mox, gy + H * 0.02, H * 0.4, t)
    elif scene in ("city", "balcony", "rooftop"):
        rng = random.Random(11)

        def far_city(fd):
            x = -W * 0.15 + fox
            while x < W * 1.15:
                bw = W * rng.uniform(0.07, 0.13)
                bh = H * rng.uniform(0.28, 0.55)
                fd.rectangle([x, gy - bh, x + bw, gy], fill=(150, 140, 175))
                x += bw + W * 0.012
        _blurred(img, far_city, blur)
        rng = random.Random(12)
        x = -W * 0.12 + mox
        while x < W * 1.12:                                       # mid buildings
            bw = W * rng.uniform(0.1, 0.17)
            bh = H * rng.uniform(0.2, 0.42)
            col = rng.choice([(205, 160, 140), (180, 170, 200),
                              (220, 190, 160), (165, 185, 205)])
            d.rectangle([x, gy - bh, x + bw, gy], fill=col)
            for wy in range(3):
                for wx in range(3):
                    lit = (hash((int(x), wx, wy)) % 3 == 0)
                    d.rectangle([x + bw * (0.15 + wx * 0.28),
                                 gy - bh + bh * (0.15 + wy * 0.28),
                                 x + bw * (0.32 + wx * 0.28),
                                 gy - bh + bh * (0.32 + wy * 0.28)],
                                fill=(255, 230, 150) if lit else (120, 140, 170))
            x += bw + W * 0.02
        if scene == "city":
            d.rectangle([0, gy, W, H], fill=(105, 105, 115))      # road
            for i in range(8):                                    # dashes scroll
                x = ((i * 0.16 - t * 0.05) % 1.2 - 0.1) * W
                d.rectangle([x, gy + H * 0.055, x + W * 0.07, gy + H * 0.07],
                            fill=(250, 240, 200))
        else:                                                     # roof / balcony slab
            d.rectangle([0, gy, W, H], fill=(185, 130, 105))
            for i in range(9):                                    # roof tiles
                x = i * W / 8 + gox * 0.4
                d.arc([x - W * 0.07, gy - H * 0.015, x + W * 0.07,
                       gy + H * 0.05], 0, 180, fill=(160, 105, 82),
                      width=max(2, H // 180))
            # clothes line: one wind for cloth, hair, plants
            lx0, lx1, ly = W * 0.05 + mox, W * 0.42 + mox, H * 0.3 + moy
            d.line([(lx0, ly), (lx1, ly + H * 0.02)], fill=(90, 70, 60), width=2)
            for i, col in enumerate([(240, 120, 140), (120, 190, 240),
                                     (250, 220, 120)]):
                cx = lx0 + (lx1 - lx0) * (0.18 + 0.3 * i)
                sway = math.sin(t * 2.2 + i * 1.7) * W * 0.008
                d.polygon([(cx, ly + H * 0.01), (cx + W * 0.07, ly + H * 0.012),
                           (cx + W * 0.07 + sway, ly + H * 0.13),
                           (cx + sway, ly + H * 0.13)], fill=col)
            # water tank + chimney (rooftop chase landmarks)
            d.rectangle([W * 0.78 + mox, gy - H * 0.17, W * 0.92 + mox, gy],
                        fill=(90, 100, 115))
            d.ellipse([W * 0.78 + mox, gy - H * 0.2, W * 0.92 + mox,
                       gy - H * 0.14], fill=(110, 122, 140))
    return gy


def paint_front(img, scene, t, cam=(0.0, 0.0, 1.0)):
    """Foreground sheet drawn OVER character feet: depth cue + life."""
    scene = scene if scene in SCENES else "field"
    W, H = img.size
    ox, oy = layer_offset(DEPTHS["foreground"], cam[0], cam[1], W, H)
    d = ImageDraw.Draw(img)
    if scene in ("field", "farm", "forest", "night", "river", "rain"):
        rng = random.Random(21)
        for i in range(46):                                       # grass blades
            x = rng.random() * W + ox
            h = H * rng.uniform(0.03, 0.075)
            sway = math.sin(t * 2.0 + i * 1.3) * W * 0.006       # same wind
            col = (46, 140, 58) if scene != "night" else (16, 52, 40)
            d.line([(x, H), (x + sway, H - h)], fill=col,
                   width=max(2, W // 300))
        if scene in ("field", "farm"):
            for i in range(9):                                    # flowers bob
                x = (0.06 + i * 0.11) * W + ox
                y = H * 0.95 + math.sin(t * 2.4 + i * 2) * H * 0.004
                col = [(245, 120, 150), (255, 210, 80), (200, 150, 250)][i % 3]
                for a in range(5):
                    px = x + math.cos(a * 1.256) * W * 0.008
                    py = y + math.sin(a * 1.256) * W * 0.008
                    d.ellipse([px - W * 0.007, py - W * 0.007,
                               px + W * 0.007, py + W * 0.007], fill=col)
    elif scene in ("balcony", "rooftop"):
        rail_y = H * 0.93 + oy
        d.rectangle([0, rail_y, W, rail_y + H * 0.014], fill=(80, 62, 50))
        for i in range(15):
            x = i * W / 14 + ox
            d.rectangle([x, rail_y, x + W * 0.008, H], fill=(95, 74, 58))
    elif scene in ("room", "dining"):
        d.rectangle([0, H * 0.965, W, H], fill=(140, 95, 62))     # skirting
