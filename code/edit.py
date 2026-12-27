"""Video EDITING suite (v4.0): cut dead air/fillers, color grades,
speed ramps, punch-in zooms. Works in Claude's sandbox with ffmpeg only.
"""
import re
import subprocess


def _run(cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True)


def detect_silences(video, noise_db=-35, min_silence=0.35):
    """Return [(start, end), ...] silent stretches via ffmpeg silencedetect."""
    p = subprocess.run(
        ["ffmpeg", "-i", video, "-af",
         f"silencedetect=noise={noise_db}dB:d={min_silence}",
         "-f", "null", "-"], capture_output=True, text=True)
    starts = [float(m) for m in re.findall(r"silence_start: ([\d.]+)", p.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end: ([\d.]+)", p.stderr)]
    return list(zip(starts, ends))


def keep_segments(duration, silences, pad=0.08, min_keep=0.25):
    """Invert silences into keep-segments with a little breathing pad."""
    keeps, cursor = [], 0.0
    for s, e in silences:
        if s - cursor > min_keep:
            keeps.append((cursor, min(s + pad, duration)))
        cursor = max(cursor, e - pad)
    if duration - cursor > min_keep:
        keeps.append((cursor, duration))
    return keeps


def apply_cuts(video, keeps, out):
    """Cut to keep-segments and stitch, audio included, frame-accurate."""
    parts = []
    for i, (s, e) in enumerate(keeps):
        parts.append(
            f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS[v{i}];"
            f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS[a{i}]")
    labels = "".join(f"[v{i}][a{i}]" for i in range(len(keeps)))
    fc = ";".join(parts) + f";{labels}concat=n={len(keeps)}:v=1:a=1[v][a]"
    _run(["ffmpeg", "-y", "-v", "error", "-i", video, "-filter_complex", fc,
          "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "17",
          "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", out])
    return out


GRADES = {
    "cinematic": "eq=contrast=1.12:saturation=0.88:brightness=-0.02,"
                 "colorbalance=rs=0.06:bs=-0.08",
    "warm": "eq=saturation=1.15:brightness=0.02,colorbalance=rs=0.10:gs=0.03:bs=-0.10",
    "cool_editorial": "eq=contrast=1.18:saturation=0.75:brightness=-0.04,"
                      "colorbalance=bs=0.10:rs=-0.05",
    "vivid_pop": "eq=contrast=1.08:saturation=1.35",
    "soft_pastel": "eq=contrast=0.92:saturation=0.85:brightness=0.05",
    "mono": "hue=s=0,eq=contrast=1.15",
}


def color_grade(video, preset, out):
    if preset not in GRADES:
        raise ValueError(f"unknown grade {preset}; choose {sorted(GRADES)}")
    _run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf", GRADES[preset],
          "-c:v", "libx264", "-crf", "17", "-preset", "slow",
          "-pix_fmt", "yuv420p", "-c:a", "copy", out])
    return out


def speed_ramp(video, factor, out):
    """factor>1 faster, <1 slow motion. Audio tempo follows (0.5..2 steps)."""
    if not 0.25 <= factor <= 4.0:
        raise ValueError("factor must be 0.25..4.0")
    atempo = []
    f = factor
    while f > 2.0:
        atempo.append("atempo=2.0"); f /= 2.0
    while f < 0.5:
        atempo.append("atempo=0.5"); f /= 0.5
    atempo.append(f"atempo={f:.4f}")
    _run(["ffmpeg", "-y", "-v", "error", "-i", video,
          "-filter_complex",
          f"[0:v]setpts={1/factor:.4f}*PTS[v];[0:a]{','.join(atempo)}[a]",
          "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "17",
          "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", out])
    return out


def punch_in(video, zoom, out, cx=0.5, cy=0.42):
    """Crop-zoom toward a focus point (face default), same output size."""
    if zoom <= 1.0:
        raise ValueError("zoom must be > 1")
    probe = _run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                  "-show_entries", "stream=width,height", "-of", "csv=p=0",
                  video]).stdout.strip().split(",")
    W, H = int(probe[0]), int(probe[1])
    vf = (f"crop=iw/{zoom}:ih/{zoom}:(iw-iw/{zoom})*{cx}:(ih-ih/{zoom})*{cy},"
          f"scale={W}:{H}")
    _run(["ffmpeg", "-y", "-v", "error", "-i", video, "-vf", vf,
          "-c:v", "libx264", "-crf", "17", "-preset", "slow",
          "-pix_fmt", "yuv420p", "-c:a", "copy", out])
    return out
