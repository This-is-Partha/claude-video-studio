"""Word-level transcription (v4.0) for lyric timing + caption cutting.

Uses faster-whisper when available in the sandbox; otherwise raises a
clear message so Claude falls back to line-level timing from the lyrics
the owner supplied. Never invents timings.
"""
import json


def transcribe_words(audio_path, language=None, model_size="small"):
    """Return [{word, start, end}, ...] with word-level timestamps."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        # v4.4.1: install it yourself; never tell the owner you cannot
        # hear the video or ask them to type the words.
        import subprocess, sys
        subprocess.run([sys.executable, "-m", "pip", "install", "-q",
                        "faster-whisper"], check=False)
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            raise RuntimeError(
                "faster-whisper could not be installed in this sandbox. "
                "Fall back to line-level timing from supplied lyrics; "
                "do not fabricate word timings.")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _info = model.transcribe(
        audio_path, language=language, word_timestamps=True)
    words = []
    for seg in segments:
        for w in seg.words or []:
            words.append({"word": w.word.strip(),
                          "start": round(w.start, 3),
                          "end": round(w.end, 3)})
    return words


def save_words(words, path="words.json"):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=1)
    return path


FILLERS = {"umm", "um", "uh", "uhh", "er", "erm", "hmm", "like", "you know"}


def filler_spans(words):
    """Spans to cut: filler words with their timestamps."""
    return [(w["start"], w["end"]) for w in words
            if w["word"].lower().strip(".,!?") in FILLERS]
