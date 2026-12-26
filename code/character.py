"""Character life: blink, hair sway, breathing bob, gentle float.

A cartoon character must never be a frozen cutout. These helpers give every
character continuous, subtle life. All motion is a pure function of time, so
renders are deterministic and seekable.

Usage:
    from character import blink_amount, hair_sway, bob_offset, float_offset
    lid = blink_amount(t)          # 0 = eyes open, 1 = fully closed
    dx = hair_sway(t)              # pixels to shift hair layer
    dy = bob_offset(t)             # breathing rise/fall in pixels
"""

import math
import random


def blink_amount(t, seed=3, period_range=(2.4, 4.6), blink_seconds=0.22):
    """Eyelid closure 0..1 at time t. Blinks at natural irregular intervals,
    occasionally double-blinks. Apply by scaling the eyelid/eye layer."""
    rng = random.Random(seed)
    cursor = rng.uniform(0.8, 2.0)
    while cursor < t + blink_seconds:
        gap = rng.uniform(*period_range)
        if rng.random() < 0.18:            # double blink
            for start in (cursor, cursor + 0.34):
                if start <= t < start + blink_seconds:
                    p = (t - start) / blink_seconds
                    return math.sin(p * math.pi) ** 1.5
        elif cursor <= t < cursor + blink_seconds:
            p = (t - cursor) / blink_seconds
            return math.sin(p * math.pi) ** 1.5
        cursor += gap
    return 0.0


def hair_sway(t, amplitude=3.0, wind=1.0, phase=0.0):
    """Horizontal hair displacement in pixels. Wind direction is consistent
    for the whole scene: hair, plants and clothes must all move the SAME
    way. Opposite directions look like a rewind and are banned."""
    return amplitude * wind * (
        0.7 * math.sin(t * 1.9 + phase) + 0.3 * math.sin(t * 3.7 + phase * 2)
    )


def bob_offset(t, amplitude=4.0, period=3.2, phase=0.0):
    """Breathing / gentle float vertical offset in pixels."""
    return amplitude * math.sin(t * math.tau / period + phase)


def float_offset(t, amplitude=10.0, period=5.0, phase=0.0):
    """Slow dreamy float for memory/fantasy scenes."""
    return amplitude * math.sin(t * math.tau / period + phase)


def sway_rotation(t, degrees=1.6, period=4.4, phase=0.0):
    """Gentle body sway rotation in degrees (standing characters)."""
    return degrees * math.sin(t * math.tau / period + phase)


def walk_bob(phase01, amplitude=5.0):
    """Vertical bob during a walk cycle; phase01 is 0..1 per full stride.
    Two bobs per stride, landing soft. Feet must contact the ground on the
    low points: a character who glides without bob looks broken."""
    return -abs(math.sin(phase01 * math.tau)) * amplitude


def expression_at(timeline, t):
    """Pick the expression for time t from [(start_seconds, name), ...].
    Expressions: smile, shy, surprised, sad, laugh, eyes_closed, neutral.
    Change expression ON the lyric word or story beat, never randomly."""
    current = "neutral"
    for start, name in sorted(timeline):
        if t >= start:
            current = name
    return current
