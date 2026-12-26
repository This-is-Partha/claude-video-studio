"""Particle systems for cartoon scenes: petals, stars, rain, lanterns, fireflies.

Deterministic: the same seed always produces the same particles, so renders
are reproducible frame-for-frame. Draws onto a PIL RGBA overlay that the
caller composites over the scene.

Usage:
    from particles import ParticleField
    field = ParticleField("petals", width=1280, height=720, count=60, seed=7)
    overlay = field.render(t_seconds=12.5)   # PIL.Image RGBA, same size
    frame.alpha_composite(overlay)
"""

import math
import random

from PIL import Image, ImageDraw


class ParticleField:
    KINDS = ("petals", "stars", "rain", "lanterns", "fireflies", "snow")

    def __init__(self, kind, width, height, count=60, seed=1, wind=0.35):
        if kind not in self.KINDS:
            raise ValueError(f"kind must be one of {self.KINDS}")
        self.kind, self.w, self.h, self.wind = kind, width, height, wind
        rng = random.Random(seed)
        self.p = []
        for _ in range(count):
            self.p.append({
                "x": rng.random(),            # 0..1 across width
                "y": rng.random(),            # 0..1 phase down height
                "speed": rng.uniform(0.5, 1.4),
                "size": rng.uniform(0.6, 1.6),
                "phase": rng.uniform(0, math.tau),
                "spin": rng.uniform(-1.5, 1.5),
            })

    def _pos(self, p, t, fall_speed):
        """Wrapped position: particles recycle forever, nothing ever stops."""
        y = (p["y"] + t * fall_speed * p["speed"]) % 1.15 - 0.075
        sway = math.sin(t * 0.9 * p["speed"] + p["phase"]) * 0.012
        x = (p["x"] + sway + t * 0.004 * self.wind * p["speed"]) % 1.05 - 0.025
        return x * self.w, y * self.h

    def render(self, t):
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for p in self.p:
            if self.kind == "petals":
                x, y = self._pos(p, t, 0.045)
                r = 7 * p["size"]
                ang = p["phase"] + t * p["spin"]
                dx, dy = math.cos(ang) * r, math.sin(ang) * r * 0.55
                d.ellipse([x - r, y - r * 0.55, x + r, y + r * 0.55],
                          fill=(255, 183, 205, 215))
                d.line([x - dx, y - dy, x + dx, y + dy], fill=(255, 140, 175, 200), width=2)
            elif self.kind == "stars":
                x, y = p["x"] * self.w, p["y"] * self.h * 0.85
                tw = 0.45 + 0.55 * abs(math.sin(t * 1.6 * p["speed"] + p["phase"]))
                r = 2.2 * p["size"] * tw
                a = int(255 * tw)
                d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 246, 200, a))
                d.line([x - r * 3, y, x + r * 3, y], fill=(255, 246, 200, a // 2), width=1)
                d.line([x, y - r * 3, x, y + r * 3], fill=(255, 246, 200, a // 2), width=1)
            elif self.kind == "rain":
                x, y = self._pos(p, t, 0.85)
                ln = 26 * p["size"]
                d.line([x, y, x - ln * 0.18, y + ln], fill=(190, 215, 255, 170), width=2)
            elif self.kind == "snow":
                x, y = self._pos(p, t, 0.06)
                r = 3.5 * p["size"]
                d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 225))
            elif self.kind == "lanterns":
                # Rise slowly instead of falling; warm glow with a bright core.
                y = 1.08 - ((p["y"] + t * 0.018 * p["speed"]) % 1.16)
                x = (p["x"] + math.sin(t * 0.4 + p["phase"]) * 0.01) * self.w
                yy = y * self.h
                r = 13 * p["size"]
                for rr, a in ((r * 2.4, 36), (r * 1.5, 70), (r, 235)):
                    d.ellipse([x - rr, yy - rr * 1.15, x + rr, yy + rr * 1.15],
                              fill=(255, 176, 84, a))
                d.ellipse([x - r * 0.35, yy - r * 0.4, x + r * 0.35, yy + r * 0.4],
                          fill=(255, 226, 160, 255))
            elif self.kind == "fireflies":
                x = (p["x"] + math.sin(t * 0.35 * p["speed"] + p["phase"]) * 0.03) * self.w
                y = (p["y"] + math.cos(t * 0.28 * p["speed"] + p["phase"] * 2) * 0.03) * self.h
                glow = 0.35 + 0.65 * abs(math.sin(t * 1.1 * p["speed"] + p["phase"]))
                r = 3 * p["size"]
                d.ellipse([x - r * 3, y - r * 3, x + r * 3, y + r * 3],
                          fill=(190, 255, 140, int(60 * glow)))
                d.ellipse([x - r, y - r, x + r, y + r],
                          fill=(220, 255, 170, int(255 * glow)))
        return img
