"""Easing functions for smooth, premium motion.

Every animated value in a Premium Video Studio render must pass through an
easing function. Linear motion looks cheap and robotic; eased motion is the
single biggest difference between amateur and professional cartoon video.

All functions take t in [0, 1] and return eased progress in [0, 1]
(ease_out_back intentionally overshoots slightly past 1.0).

Usage:
    from easing import ease_out_cubic, progress, lerp
    p = progress(frame, start_frame=48, duration_frames=72)  # 0..1
    x = lerp(x_from, x_to, ease_out_cubic(p))
"""

import math


def clamp01(t: float) -> float:
    return 0.0 if t < 0.0 else 1.0 if t > 1.0 else t


def lerp(a: float, b: float, t: float) -> float:
    """Linear interpolation between a and b by t (t may overshoot)."""
    return a + (b - a) * t


def progress(frame: float, start_frame: float, duration_frames: float) -> float:
    """Clamped 0..1 progress of an animation at a given frame."""
    if duration_frames <= 0:
        return 1.0
    return clamp01((frame - start_frame) / duration_frames)


# --- Standard easing curves -------------------------------------------------

def linear(t: float) -> float:
    return clamp01(t)


def ease_in_quad(t: float) -> float:
    t = clamp01(t)
    return t * t


def ease_out_quad(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 2


def ease_in_out_quad(t: float) -> float:
    t = clamp01(t)
    return 2 * t * t if t < 0.5 else 1.0 - ((-2 * t + 2) ** 2) / 2


def ease_out_cubic(t: float) -> float:
    """Default for elements arriving on screen: fast start, soft landing."""
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    """Default for camera moves."""
    t = clamp01(t)
    return 4 * t ** 3 if t < 0.5 else 1.0 - ((-2 * t + 2) ** 3) / 2


def ease_out_quart(t: float) -> float:
    t = clamp01(t)
    return 1.0 - (1.0 - t) ** 4


def ease_out_back(t: float, overshoot: float = 1.70158) -> float:
    """Slight overshoot then settle. Use for pop-ins that should feel alive,
    never for fast corner pop-ins (those are banned by the studio rules)."""
    t = clamp01(t)
    c = overshoot
    return 1.0 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def ease_out_elastic(t: float) -> float:
    t = clamp01(t)
    if t in (0.0, 1.0):
        return t
    return (2 ** (-10 * t)) * math.sin((t * 10 - 0.75) * (2 * math.pi / 3)) + 1


def smoothstep(t: float) -> float:
    t = clamp01(t)
    return t * t * (3 - 2 * t)


def cubic_bezier(t: float, x1: float, y1: float, x2: float, y2: float) -> float:
    """CSS-style cubic-bezier easing, solved numerically.

    Studio defaults:
      arrivals: cubic_bezier(t, 0.2, 0.9, 0.3, 1.0)
      camera:   cubic_bezier(t, 0.6, 0.0, 0.3, 1.0)
    """
    t = clamp01(t)

    def curve(u, p1, p2):
        v = 1 - u
        return 3 * v * v * u * p1 + 3 * v * u * u * p2 + u ** 3

    # Invert x(u) = t with Newton iterations, then return y(u).
    u = t
    for _ in range(8):
        x = curve(u, x1, x2) - t
        if abs(x) < 1e-6:
            break
        v = 1 - u
        dx = 3 * v * v * x1 + 6 * v * u * (x2 - x1) + 3 * u * u * (1 - x2)
        if abs(dx) < 1e-6:
            break
        u -= x / dx
        u = clamp01(u)
    return curve(u, y1, y2)


def arrival(t: float) -> float:
    """Studio default easing for elements entering the scene."""
    return cubic_bezier(t, 0.2, 0.9, 0.3, 1.0)


def camera(t: float) -> float:
    """Studio default easing for camera moves."""
    return cubic_bezier(t, 0.6, 0.0, 0.3, 1.0)
