"""2D jointed character puppet (PIL). Build once, pose per scene.

Angles in degrees, 0 = pointing down for limbs, positive = forward swing
(toward facing direction). Draw order: far limbs, torso, head, near limbs.
Hands always have fingers. Walk cycle has knee bend, counter-swing, bob.
"""
import math
from PIL import Image, ImageDraw

try:
    from character import blink_amount
except ImportError:  # when imported as a package module
    from .character import blink_amount


def _pt(x, y, length, angle_deg, facing=1):
    a = math.radians(angle_deg)
    return (x + facing * length * math.sin(a), y + length * math.cos(a))


class Character:
    def __init__(self, skin=(244, 194, 155), hair=(40, 30, 25),
                 shirt=(245, 197, 66), pants=(70, 90, 140),
                 hair_style="short", head_ratio=0.22):
        self.skin, self.hair, self.shirt, self.pants = skin, hair, shirt, pants
        self.hair_style = hair_style
        self.head_ratio = head_ratio

    # -- poses: dict of joint angles -------------------------------------
    @staticmethod
    def idle_pose(t=0.0):
        sway = 2.0 * math.sin(t * 1.4)
        return dict(hip_tilt=sway * 0.3, torso_lean=sway * 0.4,
                    arm_l=6 + sway, elbow_l=10, arm_r=-6 + sway, elbow_r=10,
                    leg_l=3, knee_l=2, leg_r=-3, knee_r=2, bob=0.0)

    @staticmethod
    def walk_pose(phase):
        """phase 0..1 per full cycle (two steps)."""
        s = math.sin(phase * 2 * math.pi)
        c = math.cos(phase * 2 * math.pi)
        lift_l = max(0.0, math.sin(phase * 2 * math.pi + 0.6))
        lift_r = max(0.0, math.sin(phase * 2 * math.pi + math.pi + 0.6))
        return dict(hip_tilt=3 * s, torso_lean=4,
                    arm_l=-26 * s, elbow_l=18 + 10 * max(0, -s),
                    arm_r=26 * s, elbow_r=18 + 10 * max(0, s),
                    leg_l=30 * s, knee_l=42 * lift_r,
                    leg_r=-30 * s, knee_r=42 * lift_l,
                    bob=abs(c) * 0.02)

    @staticmethod
    def wave_pose(t=0.0):
        return dict(hip_tilt=0, torso_lean=2,
                    arm_l=8, elbow_l=12,
                    arm_r=155 + 18 * math.sin(t * 7), elbow_r=25,
                    leg_l=4, knee_l=2, leg_r=-4, knee_r=2, bob=0.0)

    @staticmethod
    def hold_pose():
        """Both hands forward holding a book/paper at chest height."""
        return dict(hip_tilt=0, torso_lean=6,
                    arm_l=35, elbow_l=-55, arm_r=35, elbow_r=-55,
                    leg_l=4, knee_l=2, leg_r=-4, knee_r=2, bob=0.0)

    # -- drawing ----------------------------------------------------------
    def _limb(self, d, x, y, l1, l2, a1, a2, color, width, facing,
              hand=False, foot=False):
        jx, jy = _pt(x, y, l1, a1, facing)
        ex, ey = _pt(jx, jy, l2, a1 - a2 if hand else a1 + a2, facing)
        d.line([x, y, jx, jy], fill=color, width=width)
        d.line([jx, jy, ex, ey], fill=color, width=max(2, width - 2))
        d.ellipse([jx - width / 2, jy - width / 2, jx + width / 2,
                   jy + width / 2], fill=color)
        if hand:
            self._hand(d, ex, ey, a1 - a2, width, facing)
        if foot:
            fx = ex + facing * width * 1.5
            d.line([ex, ey, fx, ey], fill=(50, 40, 35), width=max(3, width - 1))
        return ex, ey

    def _hand(self, d, x, y, angle, width, facing):
        r = width * 0.62
        d.ellipse([x - r, y - r, x + r, y + r], fill=self.skin)
        for i, spread in enumerate((-24, -8, 8, 24)):  # four fingers
            fx, fy = _pt(x, y, r * 1.7, angle + spread, facing)
            d.line([x, y, fx, fy], fill=self.skin, width=max(2, width // 3))
        tx, ty = _pt(x, y, r * 1.3, angle + 55 * facing, facing)  # thumb
        d.line([x, y, tx, ty], fill=self.skin, width=max(2, width // 3))

    def draw(self, img, cx, ground_y, height, pose, facing=1,
             expression="smile", t=0.0):
        d = ImageDraw.Draw(img)
        H = height
        head_r = H * self.head_ratio / 2
        leg = H * 0.42
        torso = H * 0.34
        bob = pose.get("bob", 0.0) * H
        hip_y = ground_y - leg + bob
        lean = math.radians(pose.get("torso_lean", 0))
        neck_x = cx + facing * math.sin(lean) * torso
        neck_y = hip_y - math.cos(lean) * torso
        limb_w = max(3, int(H * 0.045))
        tw = H * 0.11
        far = tuple(int(c * 0.82) for c in self.pants)
        far_shirt = tuple(int(c * 0.85) for c in self.shirt)
        # far leg + far arm (behind torso)
        self._limb(d, cx, hip_y, leg / 2, leg / 2, pose["leg_l"],
                   pose["knee_l"], far, limb_w, facing, foot=True)
        self._limb(d, neck_x - tw * 0.85, neck_y + H * 0.03, H * 0.17,
                   H * 0.15, pose["arm_l"], pose["elbow_l"], far_shirt,
                   limb_w, facing, hand=True)
        # torso
        d.polygon([(cx - tw, hip_y), (cx + tw, hip_y),
                   (neck_x + tw * 0.85, neck_y), (neck_x - tw * 0.85, neck_y)],
                  fill=self.shirt)
        # near leg + near arm
        self._limb(d, cx, hip_y, leg / 2, leg / 2, pose["leg_r"],
                   pose["knee_r"], self.pants, limb_w, facing, foot=True)
        self._limb(d, neck_x + tw * 0.85, neck_y + H * 0.03, H * 0.17,
                   H * 0.15, pose["arm_r"], pose["elbow_r"], self.shirt,
                   limb_w, facing, hand=True)
        # head
        hx, hy = neck_x, neck_y - head_r * 0.92
        d.ellipse([hx - head_r, hy - head_r, hx + head_r, hy + head_r],
                  fill=self.skin)
        # hair: cap + optional long sides, sway with wind handled by caller
        d.pieslice([hx - head_r, hy - head_r * 1.05, hx + head_r,
                    hy + head_r * 0.55], 180, 360, fill=self.hair)
        if self.hair_style == "long":
            for sgn in (-1, 1):
                d.polygon([(hx + sgn * head_r * 0.95, hy - head_r * 0.4),
                           (hx + sgn * head_r * 0.55, hy - head_r * 0.4),
                           (hx + sgn * head_r * 0.8, hy + head_r * 2.1)],
                          fill=self.hair)
        # face
        blink = blink_amount(t)
        eye_y = hy + head_r * 0.05
        for sgn in (-1, 1):
            ex = hx + sgn * head_r * 0.36 + facing * head_r * 0.08
            if expression == "eyes_closed" or blink > 0.6:
                d.line([ex - head_r * 0.14, eye_y, ex + head_r * 0.14, eye_y],
                       fill=(30, 25, 20), width=max(2, int(head_r * 0.07)))
            else:
                er = head_r * 0.11 * (1 - 0.75 * blink)
                d.ellipse([ex - er, eye_y - er * 1.3, ex + er,
                           eye_y + er * 1.3], fill=(30, 25, 20))
            brow_y = eye_y - head_r * 0.34
            lift = head_r * (0.14 if expression == "surprised" else 0.0)
            d.line([ex - head_r * 0.16, brow_y - lift,
                    ex + head_r * 0.16, brow_y - lift],
                   fill=self.hair, width=max(2, int(head_r * 0.08)))
        my = hy + head_r * 0.48
        mw = head_r * 0.34
        if expression in ("smile", "laugh", "shy"):
            d.arc([hx - mw, my - head_r * 0.3, hx + mw, my + head_r * 0.3],
                  15, 165, fill=(120, 60, 50),
                  width=max(2, int(head_r * 0.08)))
            if expression == "shy":
                for sgn in (-1, 1):
                    bx = hx + sgn * head_r * 0.58
                    d.ellipse([bx - head_r * 0.18, my - head_r * 0.22,
                               bx + head_r * 0.18, my + head_r * 0.05],
                              fill=(248, 165, 165))
        elif expression == "sad":
            d.arc([hx - mw, my, hx + mw, my + head_r * 0.55], 200, 340,
                  fill=(120, 60, 50), width=max(2, int(head_r * 0.08)))
        elif expression == "surprised":
            d.ellipse([hx - head_r * 0.13, my - head_r * 0.1,
                       hx + head_r * 0.13, my + head_r * 0.24],
                      fill=(120, 60, 50))
        else:  # neutral
            d.line([hx - mw * 0.7, my, hx + mw * 0.7, my],
                   fill=(120, 60, 50), width=max(2, int(head_r * 0.07)))
        return img
