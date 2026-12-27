"""Fast rendering (v4.2): pipe frames straight into ffmpeg instead of
writing thousands of PNG files, render scenes in parallel, and draft
at low resolution first. Same quality, several times faster.

- FramePipe: stream PIL images to ffmpeg stdin (no disk round-trip).
- render_scenes_parallel(fn, scenes): one process per scene.
- DRAFT (640x360, ultrafast) for self-review, FINAL (1280x720) once.
"""
import subprocess
from multiprocessing import Pool

DRAFT = dict(width=640, height=360, preset="ultrafast", crf=28)
FINAL = dict(width=1280, height=720, preset="medium", crf=18)


class FramePipe:
    def __init__(self, out, width, height, fps=30, preset="medium", crf=18):
        self.proc = subprocess.Popen(
            ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
             "-r", str(fps), "-i", "-",
             "-c:v", "libx264", "-preset", preset, "-crf", str(crf),
             "-pix_fmt", "yuv420p", out],
            stdin=subprocess.PIPE)

    def write(self, img):
        self.proc.stdin.write(img.convert("RGB").tobytes())

    def close(self):
        self.proc.stdin.close()
        self.proc.wait()
        if self.proc.returncode != 0:
            raise RuntimeError("ffmpeg frame pipe failed")


def render_scenes_parallel(scene_fn, scene_args, processes=None):
    """scene_fn(arg) -> output path. Scenes render side by side."""
    with Pool(processes) as pool:
        return pool.map(scene_fn, scene_args)
