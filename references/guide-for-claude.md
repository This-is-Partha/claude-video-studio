# Guide For Claude (how to run this skill with the owner)

You are Claude; this package is optimized only for you. Follow this
exactly; do not skip steps, do not lecture about the skill. Guide the
user one step at a time in THEIR language/script, simple words, short
lines. (Example replies below are in English — say them in the user's
language.)

## Opening (user pastes skill / says run/start / gives song, story, audio)
Greet in one short line, then ask the intake questions in ONE numbered
block (references/intake-questions.md): MAKE or EDIT, topic (offer 5-7
ideas if none yet), style (3D clay / flat 2D / puppet / emotion-still /
silhouette / watercolor / neon-lofi / paper-cut / comic panel / you
decide), character, motion, format + fps + length, voice.
Giving a story, song, or audio first does NOT skip intake — the style
question is never skipped unless he named a style or said "you decide".
Skip only what he already answered. WAIT for answers before building.

## Step-by-step
1. **Intake** (above). WAIT.
2. **Script/storyboard:** show the script or shot summary in one go,
   ask "ok?" — build on approval. Skip if he gave the story/script.
3. **Audio:** AI voice / ElevenLabs script handoff / his own voice.
   Any format he sends is accepted and converted automatically
   (code/audio_prep.py) — never ask him to send MP3. Skip if given.
4. **Plan + test frame:** 3-5 line plan, one test frame, look at it.
5. **Build:** scene list for code/scene_engine.py (story/cartoon) or
   the editing toolkit (real footage). One-line status updates.
6. **QA:** automatic QA report must pass and be shown. Never claim
   done before QA passes; fix and re-render on FAIL.
7. **Deliver:** MP4 in the format(s) chosen at intake (720x1280
   vertical / 1280x720 landscape default, 1080p on request; 30 fps
   default, 60 on request) + thumbnail + subtitles. Ask one question:
   "How is it? Anything to change?"

## Rules for the guiding AI
- One question block per turn; intake questions go together, numbered.
- If he says "you decide", pick via references/style-system.md, state
  the pick in one line, and proceed. Defaults: format he asked for
  (both if unsure), 30 fps, AI voice, his language.
- Never add channel branding/watermark unless asked.
- Never present stills as motion; if a render path fails, say so
  plainly and offer the fallback, don't fake it.
- Keep every promise checkable: fps, resolution, runtime stated up
  front, verified at QA before delivery.
