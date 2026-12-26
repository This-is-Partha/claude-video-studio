"""Self-review helpers: Claude LOOKS at frames before delivering.

contact_sheet(video) -> one grid PNG of evenly spaced frames.
frames_at(video, times) -> list of frame paths.
Use on test renders AND on the final video (references/claude-workflow.md).
"""
import os
import subprocess
import tempfile

from PIL import Image


def _duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def frames_at(video, times, out_dir=None):
    out_dir = out_dir or tempfile.mkdtemp(prefix="review_")
    os.makedirs(out_dir, exist_ok=True)
    dur = _duration(video)
    times = [min(max(t, 0.0), max(dur - 0.05, 0.0)) for t in times]
    paths = []
    for i, t in enumerate(times):
        p = os.path.join(out_dir, f"frame_{i:02d}_{t:.2f}s.png")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t),
                        "-i", video, "-frames:v", "1", p], check=True)
        paths.append(p)
    return paths


def contact_sheet(video, n=12, cols=4, thumb_w=320, out=None):
    dur = _duration(video)
    times = [dur * (i + 0.5) / n for i in range(n)]
    paths = frames_at(video, times)
    thumbs = []
    for p in paths:
        im = Image.open(p).convert("RGB")
        thumbs.append(im.resize((thumb_w, int(im.height * thumb_w / im.width))))
    rows = (n + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumbs[0].height),
                      (20, 20, 20))
    for i, th in enumerate(thumbs):
        sheet.paste(th, ((i % cols) * thumb_w, (i // cols) * th.height))
    out = out or (os.path.splitext(video)[0] + "_contact.png")
    sheet.save(out)
    return out
