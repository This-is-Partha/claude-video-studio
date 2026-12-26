"""Beat detection for lyric videos: find the song's pulse so scene changes,
petal bursts and light flashes land exactly on the beat.

No heavy dependencies: ffmpeg decodes the audio, numpy does onset-energy
analysis with adaptive peak picking.

Usage:
    from beat_detect import detect_beats, nearest_beat
    beats = detect_beats("song.m4a")          # [0.48, 0.97, 1.45, ...] seconds
    cut = nearest_beat(beats, 10.0)           # snap a scene cut to the beat
"""

import os
import subprocess

import numpy as np


def _decode_mono(path, sr=22050):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr),
           "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32), sr


def detect_beats(path, min_gap=0.28):
    if not os.path.exists(path):
        raise FileNotFoundError(f"audio not found: {path}")
    """Return beat onset times in seconds (sorted list of floats)."""
    y, sr = _decode_mono(path)
    if len(y) < sr:
        return []
    # Short-time energy in 10 ms hops, then onset strength = positive change.
    hop = sr // 100
    frames = len(y) // hop
    energy = np.sqrt(np.mean(y[:frames * hop].reshape(frames, hop) ** 2, axis=1))
    onset = np.maximum(np.diff(energy, prepend=energy[0]), 0)
    # Adaptive threshold: local median + fraction of local max, 1 s window.
    win = 100
    beats, last = [], -1e9
    for i in range(2, frames - 2):
        lo, hi = max(0, i - win), min(frames, i + win)
        local = onset[lo:hi]
        thresh = np.median(local) + 0.45 * (local.max() - np.median(local))
        if (onset[i] > thresh and onset[i] >= onset[i - 1]
                and onset[i] >= onset[i + 1]):
            t = i * hop / sr
            if t - last >= min_gap:
                beats.append(round(float(t), 3))
                last = t
    return beats


def estimate_bpm(beats):
    if len(beats) < 4:
        return None
    gaps = np.diff(beats)
    gaps = gaps[(gaps > 0.25) & (gaps < 1.2)]
    if len(gaps) == 0:
        return None
    return round(float(60.0 / np.median(gaps)), 1)


def nearest_beat(beats, t):
    """Snap time t to the closest detected beat (returns t if no beats)."""
    if not beats:
        return t
    return min(beats, key=lambda b: abs(b - t))
