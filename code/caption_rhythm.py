"""Caption rhythm (v4.4): captions are seasoning, not the whole meal.

A 4-minute video has thousands of words. Writing every word as a caption
turns the video into a book. This module chunks word timings into short
caption beats and marks the rhythm: caption / gap / visual / hook.

Rules encoded here and in references/caption-rhythm.md:
- 3-5 words per caption chunk, synced to speech.
- Gaps: let faces and scenes breathe; no caption during reaction beats.
- Visual beats: some lines are shown as a picture/animation, not text.
- Hook beats: the strongest line goes big (glass panel or full-screen).
- Key words highlighted, the rest plain.
"""
from __future__ import annotations

HOOK_WORDS = {"never", "always", "secret", "free", "stop", "wait",
              "\u0995\u0996\u09a8\u09cb", "\u09b8\u09ac\u09b8\u09ae\u09af\u09bc", "\u0997\u09cb\u09aa\u09a8", "\u09a5\u09be\u09ae\u09cb", "\u09a6\u09be\u0981\u09a1\u09bc\u09be\u0993"}  # Bengali hook words (kokhono, sobsomoy, gopon, thamo, darao)


def chunk_words(words: list[dict], max_words: int = 4,
                max_gap: float = 0.6) -> list[dict]:
    """Group [{word,start,end}] into caption chunks of <= max_words,
    breaking on pauses longer than max_gap seconds."""
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or w["start"] - cur[-1]["end"] > max_gap):
            chunks.append(_chunk(cur)); cur = []
        cur.append(w)
    if cur:
        chunks.append(_chunk(cur))
    return chunks


def _chunk(ws: list[dict]) -> dict:
    text = " ".join(w["word"] for w in ws)
    hook = any(w["word"].strip(".,!?").lower() in HOOK_WORDS for w in ws)
    return {"text": text, "words": ws, "start": ws[0]["start"],
            "end": ws[-1]["end"], "kind": "hook" if hook else "caption"}


def rhythm_plan(words: list[dict], visual_lines: set[int] | None = None) -> list[dict]:
    """Full rhythm: caption chunks with kinds caption/hook/visual/gap.

    visual_lines: chunk indexes to show as a picture instead of text
    (Claude picks these from the script: lines that describe an image).
    Gaps are inserted where speech pauses > 1.2s (reaction/breath beats).
    """
    visual_lines = visual_lines or set()
    plan, prev_end = [], None
    for i, c in enumerate(chunk_words(words)):
        if prev_end is not None and c["start"] - prev_end > 1.2:
            plan.append({"kind": "gap", "start": prev_end, "end": c["start"],
                         "text": ""})
        if i in visual_lines:
            c = {**c, "kind": "visual"}
        plan.append(c)
        prev_end = c["end"]
    return plan
