"""Lip-sync (v4.1): mouth openness from audio amplitude or word timing.

amplitude_track(audio) -> [(t, openness 0..1)] sampled every 40ms.
mouth_at(track, t) -> openness; draw with puppet by scaling mouth height,
or use mouth_shape(openness) -> 'closed'|'small'|'open'|'wide'.
"""
import subprocess
import struct


def amplitude_track(audio_path, step=0.04):
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", audio_path, "-ac", "1",
         "-ar", "16000", "-f", "s16le", "-"],
        capture_output=True, check=True)
    raw = p.stdout
    samples = struct.unpack(f"<{len(raw)//2}h", raw[:len(raw)//2*2])
    per = int(16000 * step)
    track = []
    peak = 1.0
    vals = []
    for i in range(0, len(samples), per):
        chunk = samples[i:i + per]
        if not chunk:
            break
        rms = (sum(s * s for s in chunk) / len(chunk)) ** 0.5
        vals.append(rms)
        peak = max(peak, rms)
    for i, v in enumerate(vals):
        track.append((round(i * step, 3), round(min(1.0, v / peak * 1.6), 3)))
    return track


def mouth_at(track, t):
    if not track:
        return 0.0
    idx = min(int(t / 0.04), len(track) - 1)
    return track[max(idx, 0)][1]


def mouth_shape(openness):
    if openness < 0.12:
        return "closed"
    if openness < 0.38:
        return "small"
    if openness < 0.72:
        return "open"
    return "wide"
