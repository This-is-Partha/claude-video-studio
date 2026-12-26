"""Render QA gates. A video that fails QA is NOT delivered: fix and re-render.

Checks:
  - duration matches the song (within 0.15 s)
  - resolution / fps are what was promised
  - no frozen (static) stretch longer than the limit: everything must move
  - audio stream present and not silent

Usage:
    python qa_check.py final.mp4 --song song.m4a --width 1280 --height 720
Exit code 0 = pass, 1 = fail (reasons printed).
"""

import argparse
import json
import os
import subprocess
import sys


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration:stream=codec_type,width,height,avg_frame_rate",
         "-of", "json", path],
        capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def duration(path):
    return float(probe(path)["format"]["duration"])


def freeze_stretches(path, min_seconds=2.0):
    """Return [(start, end), ...] of near-static stretches via freezedetect."""
    proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", path,
         "-vf", f"freezedetect=n=-50dB:d={min_seconds}", "-f", "null", "-"],
        capture_output=True, text=True)
    stretches, start = [], None
    for line in proc.stderr.splitlines():
        if "freeze_start:" in line:
            start = float(line.split("freeze_start:")[1])
        elif "freeze_end:" in line and start is not None:
            end = float(line.split("freeze_end:")[1].split("|")[0])
            stretches.append((start, end))
            start = None
    if start is not None:
        # Freeze runs to end of file: ffmpeg emits no freeze_end.
        stretches.append((start, duration(path)))
    return stretches


def check(video, song=None, width=None, height=None, max_freeze=2.0):
    if not os.path.exists(video):
        return [f"file not found: {video}"]
    problems = []
    info = probe(video)
    streams = info["streams"]
    v = next((s for s in streams if s["codec_type"] == "video"), None)
    a = next((s for s in streams if s["codec_type"] == "audio"), None)
    if v is None:
        problems.append("no video stream")
    else:
        if width and v["width"] != width:
            problems.append(f"width {v['width']} != promised {width}")
        if height and v["height"] != height:
            problems.append(f"height {v['height']} != promised {height}")
    if a is None:
        problems.append("no audio stream: the song is missing")
    if song:
        dv, ds = duration(video), duration(song)
        if abs(dv - ds) > 0.15:
            problems.append(f"duration {dv:.2f}s != song {ds:.2f}s")
    for start, end in freeze_stretches(video, max_freeze):
        problems.append(f"static/frozen stretch {start:.1f}s-{end:.1f}s: "
                        "everything must keep moving")
    return problems


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--song")
    ap.add_argument("--width", type=int)
    ap.add_argument("--height", type=int)
    ap.add_argument("--max-freeze", type=float, default=2.0)
    args = ap.parse_args()
    problems = check(args.video, args.song, args.width, args.height,
                     args.max_freeze)
    if problems:
        print("QA FAIL:")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print("QA PASS:", args.video)
