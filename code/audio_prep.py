"""Audio preparation: accept ANY audio format, never ask the user for MP3.

probe() detects the real codec with ffprobe (never the extension).
ensure_mp3() converts m4a/xHE-AAC/wav/ogg/flac/opus/aac and audio inside
video files to MP3, normalizing loudness and sample rate in the same step
so beat detection and lip-sync stay accurate. Already-MP3 files pass
through unchanged.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path


class AudioPrepError(Exception):
    pass


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    try:
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600)
    except FileNotFoundError as e:
        raise AudioPrepError(f"Required tool not found: {cmd[0]} (is ffmpeg installed?)") from e
    if r.returncode != 0:
        raise AudioPrepError(f"Command failed: {' '.join(cmd)}\n{r.stderr.decode('utf-8','replace')[:1500]}")
    return r


def probe(path: str) -> dict:
    """Real format/codec/duration/sample-rate/channels via ffprobe."""
    if not path or not os.path.isfile(path):
        raise AudioPrepError(f"File not found: {path}")
    r = _run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path])
    data = json.loads(r.stdout.decode("utf-8", "replace"))
    audio = [s for s in data.get("streams", []) if s.get("codec_type") == "audio"]
    if not audio:
        raise AudioPrepError(f"No audio stream in: {path}")
    s, fmt = audio[0], data.get("format", {})
    dur = fmt.get("duration") or s.get("duration")
    return {
        "format": fmt.get("format_name", "unknown"),
        "codec": s.get("codec_name", "unknown"),
        "profile": s.get("profile"),
        "duration": float(dur) if dur else None,
        "sample_rate": int(s["sample_rate"]) if s.get("sample_rate") else None,
        "channels": int(s["channels"]) if s.get("channels") else None,
        "path": path,
    }


def ensure_mp3(path: str, out_dir: str | None = None) -> str:
    """Return an MP3 path for any input audio. Converts + normalizes if needed.

    Loudness: two-pass loudnorm to -14 LUFS with a true-peak limiter, so the
    output can never clip (peak stays below 1.0). Resamples to 44.1kHz stereo.
    """
    info = probe(path)
    if info["codec"] == "mp3":
        return path
    out_dir = out_dir or os.path.dirname(os.path.abspath(path))
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, Path(path).stem + ".mp3")
    if os.path.abspath(out) == os.path.abspath(path):
        out = os.path.join(out_dir, Path(path).stem + "_converted.mp3")

    # Pass 1: measure loudness.
    r = _run(["ffmpeg", "-hide_banner", "-i", path, "-vn",
              "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
              "-f", "null", "-"])
    stderr = r.stderr.decode("utf-8", "replace")
    stats = None
    start = stderr.rfind("{")
    if start >= 0:
        try:
            stats = json.loads(stderr[start:stderr.rfind("}") + 1])
        except json.JSONDecodeError:
            stats = None

    if stats and float(stats.get("input_i", "-inf").replace("-inf", "-100")) > -70:
        af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={stats['input_i']}"
              f":measured_TP={stats['input_tp']}:measured_LRA={stats['input_lra']}"
              f":measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}"
              f":linear=true,alimiter=limit=0.89")
    else:  # silent or unmeasurable: just resample, still limit peaks
        af = "alimiter=limit=0.89"

    _run(["ffmpeg", "-y", "-hide_banner", "-i", path, "-vn",
          "-af", af, "-ar", "44100", "-ac", "2",
          "-c:a", "libmp3lame", "-q:a", "2", out])
    if not os.path.exists(out) or probe(out)["codec"] != "mp3":
        raise AudioPrepError(f"Conversion failed to produce MP3: {out}")
    return out


if __name__ == "__main__":
    import tempfile, wave
    import numpy as np
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "tone.wav")
        sr, t = 44100, np.linspace(0, 2, 88200, endpoint=False)
        sig = (np.sin(2 * np.pi * 440 * t) * 0.9 * 32767).astype(np.int16)
        with wave.open(wav, "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
            wf.writeframes(sig.tobytes())
        info = probe(wav)
        print("probe:", info["codec"], info["sample_rate"], round(info["duration"], 2))
        mp3 = ensure_mp3(wav, td)
        print("ensure_mp3:", probe(mp3)["codec"], probe(mp3)["sample_rate"], probe(mp3)["channels"])
        print("idempotent:", ensure_mp3(mp3, td) == mp3)
        r = _run(["ffmpeg", "-v", "error", "-i", mp3, "-ac", "1", "-f", "f32le", "-"])
        peak = float(np.max(np.abs(np.frombuffer(r.stdout, dtype=np.float32))))
        print("peak:", round(peak, 3), "PASS" if peak <= 1.0 else "FAIL")
