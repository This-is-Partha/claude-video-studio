# Video Editing Suite (v4.0 — making AND editing, one package)

Two crafts, one studio. Intake first asks: **MAKE** (generate a cartoon
lyric video) or **EDIT** (cut/grade/caption real footage)? Then route.

## Edit workflow
1. **Transcribe** — `code/transcribe.py` word-level timings (faster-whisper
   when available; honest fallback to line timing, never fabricated).
2. **Cut** — `code/edit.py`: detect_silences -> keep_segments ->
   apply_cuts removes dead air; filler_spans removes umm/uh. Propose the
   cut, get owner OK, then render. Check every cut for jumps/pops.
3. **Captions** — static script-matched subtitles (`code/subtitles.py`)
   or kinetic word-pop captions (`code/kinetic.py`) on the beat.
4. **Look** — color grade presets: cinematic, warm, cool_editorial,
   vivid_pop, soft_pastel, mono (`edit.color_grade`).
5. **Energy** — speed_ramp for slow stretches, punch_in zooms for
   emphasis (crop from the sharpest source available).
6. **Cutout** — `code/cutout.py` removes backgrounds so text/elements
   can sit behind the head; rembg when available, flood-fill fallback.
7. **QA gate** — same as making: qa_check + contact-sheet self-review
   before delivery. Deliver the format(s) chosen at intake; blurred-fill only when
   converting a landscape master to vertical.

## Rules
- Cut on word boundaries, never mid-word. Keep 80ms breathing pad.
- Never change what the person said; removing fillers/silence only.
- Original audio stays; grade/caption layers never replace the voice.
- Recipes in recipes/ show end-to-end patterns; follow them.
