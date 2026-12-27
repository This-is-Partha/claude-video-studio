"""Sound design (v4.1): synthesized ambience + transition SFX with
ffmpeg only — rain, wind, whoosh, pop, sparkle. Mixed UNDER the song,
never replacing it.
"""
import subprocess


def _run(cmd):
    subprocess.run(cmd, check=True, capture_output=True, text=True)


SFX = {
    "rain": "anoisesrc=color=pink:amplitude=0.25,lowpass=f=1200",
    "wind": "anoisesrc=color=brown:amplitude=0.3,lowpass=f=500,"
            "tremolo=f=0.2:d=0.6",
    "whoosh": "anoisesrc=color=white:amplitude=0.5,"
              "bandpass=f=800:width_type=o:w=2,afade=t=in:d=0.25,"
              "afade=t=out:st=0.35:d=0.35",
    "pop": "sine=frequency=620,afade=t=out:d=0.12",
    "sparkle": "sine=frequency=1560,afade=t=out:d=0.5",
}


def make_sfx(kind, duration, out):
    if kind not in SFX:
        raise ValueError(f"unknown sfx {kind}; choose {sorted(SFX)}")
    _run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
          "-i", SFX[kind], "-t", str(duration), "-c:a", "aac", out])
    return out


def mix_under(video, ambience_audio, out, volume=0.12):
    """Mix ambience quietly under the video's existing audio (the song)."""
    _run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", ambience_audio,
          "-filter_complex",
          f"[1:a]volume={volume}[amb];[0:a][amb]amix=inputs=2:"
          f"duration=first:dropout_transition=0[a]",
          "-map", "0:v", "-map", "[a]", "-c:v", "copy",
          "-c:a", "aac", "-b:a", "192k", out])
    return out
