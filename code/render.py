"""Render pipeline helpers: stitch segments, overlay subtitles, mux the
owner's original song, and derive the vertical posting version.

Locked rules enforced here:
  - The owner's original song is overlaid by the renderer, never replaced
    with generated audio and never left for the owner to add later.
  - One final stitched video is delivered, not separate clips.
  - Vertical version uses blurred-background fill, never a centre crop
    (a crop cuts faces, side frames and subtitles).

Usage:
    from render import stitch, overlay_subtitles, mux_song, make_vertical
    stitch(["a.mp4", "b.mp4", "c.mp4"], "joined.mp4")
    mux_song("joined.mp4", "song.m4a", "final_landscape.mp4")
    make_vertical("final_landscape.mp4", "final_vertical.mp4")
"""

import subprocess


def _run(cmd):
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def stitch(segments, out, fps=24):
    """Concatenate same-size segments into one video (re-encoded, exact fps)."""
    inputs, filters = [], []
    for i, seg in enumerate(segments):
        inputs += ["-i", seg]
        filters.append(f"[{i}:v]settb=AVTB,fps={fps}[v{i}]")
    labels = "".join(f"[v{i}]" for i in range(len(segments)))
    filters.append(f"{labels}concat=n={len(segments)}:v=1:a=0[out]")
    _run(["ffmpeg", "-y", "-v", "error", *inputs,
          "-filter_complex", ";".join(filters), "-map", "[out]",
          "-c:v", "libx264", "-crf", "17", "-preset", "slow",
          "-pix_fmt", "yuv420p", out])
    return out


def overlay_subtitles(video, cues, out):
    """cues: [(png_path, start_seconds, end_seconds), ...] bottom-centred."""
    if not cues:
        _run(["ffmpeg", "-y", "-v", "error", "-i", video,
              "-c", "copy", out])
        return out
    inputs = ["-i", video]
    for png, _, _ in cues:
        inputs += ["-i", png]
    filters, prev = [], "0:v"
    for i, (_, start, end) in enumerate(cues, start=1):
        label = f"s{i}"
        filters.append(
            f"[{prev}][{i}:v]overlay=(W-w)/2:H-h-36:"
            f"enable='between(t,{start},{end})'[{label}]")
        prev = label
    _run(["ffmpeg", "-y", "-v", "error", *inputs,
          "-filter_complex", ";".join(filters), "-map", f"[{prev}]",
          "-map", "0:a?", "-c:v", "libx264", "-crf", "17", "-preset", "slow",
          "-pix_fmt", "yuv420p", "-c:a", "copy", out])
    return out


def mux_song(video, song, out):
    """Overlay the owner's original song; video length follows the song."""
    _run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", song,
          "-map", "0:v", "-map", "1:a", "-c:v", "copy",
          "-c:a", "aac", "-b:a", "192k", "-shortest", out])
    return out


def make_vertical(video, out, width=720, height=1280):
    """9:16 version with blurred-background fill. The full landscape frame
    stays visible; nothing is cropped."""
    fc = (f"[0:v]split[a][b];"
          f"[a]scale={width}:{height}:force_original_aspect_ratio=increase,"
          f"crop={width}:{height},gblur=sigma=42,eq=brightness=-0.08[bg];"
          f"[b]scale={width}:-2[fg];"
          f"[bg][fg]overlay=(W-w)/2:(H-h)/2[out]")
    _run(["ffmpeg", "-y", "-v", "error", "-i", video,
          "-filter_complex", fc, "-map", "[out]", "-map", "0:a?",
          "-c:v", "libx264", "-crf", "17", "-preset", "slow",
          "-pix_fmt", "yuv420p", "-c:a", "copy", out])
    return out
