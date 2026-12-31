"""Smoke tests: python -m pytest tests/ or run directly."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))
import easing, particles, subtitles, character, edit, transcribe, audio_prep, caption_rhythm, scene_cache

def test_easing():
    assert easing.ease_out_cubic(0) == 0 and easing.ease_out_cubic(1) == 1

def test_particles_deterministic():
    a = particles.ParticleField("petals", 200, 100, count=10, seed=1).render(1.0)
    b = particles.ParticleField("petals", 200, 100, count=10, seed=1).render(1.0)
    assert a.tobytes() == b.tobytes()

def test_script_detect():
    assert subtitles.detect_script("hello friend") == "latin"

def test_keep_segments():
    keeps = edit.keep_segments(10.0, [(3.0, 5.0)])
    assert keeps[0][0] == 0.0 and keeps[-1][1] == 10.0

def test_fillers():
    words = [{"word": "umm", "start": 0.0, "end": 0.4},
             {"word": "hello", "start": 0.5, "end": 0.9}]
    assert transcribe.filler_spans(words) == [(0.0, 0.4)]


def test_audio_prep_probe_missing():
    try:
        audio_prep.probe("/nonexistent/file.mp3"); assert False
    except audio_prep.AudioPrepError:
        pass

def test_caption_rhythm():
    words=[{"word":w,"start":i*0.4,"end":i*0.4+0.35} for i,w in enumerate("wait this is the secret".split())]
    plan=caption_rhythm.rhythm_plan(words)
    assert plan[0]["kind"]=="hook" and len(plan[0]["words"])<=4

def test_scene_cache_key():
    assert scene_cache.scene_key("s",{"a":1})==scene_cache.scene_key("s",{"a":1})
    assert scene_cache.scene_key("s",{"a":1})!=scene_cache.scene_key("s",{"a":2})

if __name__ == "__main__":
    test_easing(); test_particles_deterministic(); test_script_detect()
    test_keep_segments(); test_fillers(); test_audio_prep_probe_missing(); test_caption_rhythm(); test_scene_cache_key(); print("all tests pass")
