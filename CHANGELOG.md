# Changelog

## v4.3.0 — 2026-12-29 (minor: auto audio + self-update awareness)
- code/audio_prep.py: accept ANY audio format (m4a, xHE-AAC, wav, ogg,
  flac, opus, aac, audio inside video). Real codec detected with
  ffprobe, converted to MP3 with two-pass loudness normalization
  (-14 LUFS, peak-limited, never clips) and 44.1kHz stereo resample.
  Claude never asks the owner for MP3 again.
- VERSION stamp + self-update rule: an updated zip dropped into the
  same chat is recognized by Claude itself; old rules are dropped,
  new rules followed, update announced in one line.

## v4.2.1 — 2026-12-28 (patch: 9 styles everywhere)
- Bug fix: neon/lofi, paper-cut and comic panel existed only in
  README/CHANGELOG. Now in style-system profiles, intake options
  (1-10), auto-pick guide, and SKILL.md description — Claude will
  actually offer all 9 styles.

## v4.2.0 — 2026-12-27 (speed)
- render_fast.py: frames pipe straight into ffmpeg (no PNG files),
  scenes render in parallel, draft 640x360 for review then one final
  1280x720 pass. Measured 2.9x faster at identical quality/size.

## v4.1.0 — 2026-12-27 (advanced polish, all ten)
- Demo GIF in README, MIT LICENSE, badges, examples/ folder.
- Lip-sync from audio amplitude, karaoke fill subtitles, auto
  thumbnail picker, synthesized ambience/SFX mixed under the song,
  character preset library (folk/city/elder/child).
- Three more styles: neon/lofi, paper-cut, comic panel (9 total).
- Every module test-run; demo GIF generated from the studio's own
  animation demo.

## v4.0.0 — 2026-12-27 (making AND editing, one advanced studio)
- Editing suite added: word-level transcription (faster-whisper when
  available, honest fallback), silence/filler cutting, kinetic word-pop
  captions, 6 color-grade presets, speed ramps, punch-in zooms,
  background cutout (rembg / flood-fill fallback).
- Intake now routes MAKE (cartoon lyric video) vs EDIT (real footage).
- recipes/ end-to-end patterns and tests/ smoke tests added.
- Every new module test-run on synthetic media; punch-in size bug
  found and fixed during testing.

## v3.1.0 — 2026-12-26 (hyper-optimized for Claude, researched)
- Internet research on current Claude models (Opus 5.6 / Sonnet 5.6,
  2026-12-21: 1M context, 128K output, adaptive thinking, effort levels,
  stronger vision/spatial, long agentic coding) and Anthropic skill
  best practices (progressive disclosure, SKILL.md <500 lines,
  description = WHAT + WHEN, references one level deep, scripts run
  not read).
- references/claude-power.md: power map + token discipline — vision
  self-check via one contact sheet, scene-by-scene checkpointed runs,
  effort routing (low/medium/high), lean context ("chip rule").
- SKILL.md description rewritten to spec; hyper-optimization banner +
  routing added. Package stays lean: map in SKILL.md, detail on demand.

## v3.0.0 — 2026-12-26 (style system + ask-first intake, owner's rule)
- Every song gets its own kind of video: 6 style profiles (3D clay,
  flat 2D, puppet 2D, emotion-still, silhouette, watercolor),
  character designed per song, motion matched to tempo/emotion.
  references/style-system.md with an auto-pick guide.
- Claude must ASK at the start (style / character / motion / format,
  numbered options) instead of assuming — references/intake-questions.md.
  "You decide" triggers song analysis + one-line stated pick.
- Emotion-still is a first-class style: one still character, blink /
  hair / light / weather move, the song carries the video.

## v2.1.2 — 2026-12-26 (consistency + end-to-end verification)
- Removed the last "any AI" leftovers contradicting the Claude-only
  decision: guide-for-any-ai.md renamed to guide-for-claude.md, README
  and SKILL.md updated.
- End-to-end test passed: puppet walk + wave animation with petals ->
  Bengali subtitle overlay -> song mux -> QA pass -> vertical QA pass.
- Font coverage verified: Galada/HindSiliguri = Bengali, Kalam =
  Devanagari, owner's NewYorkLarge-Medium = Latin only, as designed.

## v2.1.1 — 2026-12-26 (bug-fix pass on v2.1, edge cases test-run)
- checkpoint.load: corrupt checkpoint file returned a crash; now returns
  None so a resumed session starts fresh instead of dying.
- render.overlay_subtitles: empty cue list broke ffmpeg; now passes the
  video through untouched.
- qa_check / beat_detect: missing file now gives a clear message
  instead of a raw ffmpeg traceback.
- self_review.frames_at: times beyond the video are clamped inside it,
  and the output folder is created if missing.
- Verified: all puppet expressions + left-facing, 21 SKILL.md paths
  exist, every module compiles, QA passes a real video.

## v2.1.0 — 2026-12-26 (Claude-only optimization, owner's decision)
- Package is now optimized ONLY for Claude; no Gemini/other-AI fallback.
  (Gemini turned the package into an image slideshow; Claude writes real
  animation code and renders it.)
- references/claude-workflow.md: mandatory loop — storyboard, build
  characters once, test frames FIRST and LOOK at them, fix, full render,
  QA gate, contact-sheet review of final, deliver landscape + vertical.
- code/puppet.py + references/puppet-system.md: jointed 2D character rig
  (walk cycle with knee bend/counter-swing/bob, wave, hold, idle, fingers
  always, 7 expressions, blink). Test-rendered and visually checked.
- code/self_review.py: contact sheets / frame extraction for visual QA.
- code/checkpoint.py: atomic progress checkpoints; resumed sessions
  continue scene by scene instead of restarting.

## v2.0.1 — 2026-12-26 (bug-fix pass, every module test-run)
- qa_check: freeze detection missed a video frozen to the very end
  (ffmpeg emits no freeze_end at EOF). Now closes the stretch at the
  video duration, so fully static renders correctly FAIL QA.
- subtitles: an extremely long lyric line could overflow the frame at
  minimum font size. Now scales down to fit exactly, never cut off.
- Verified by execution: easing endpoints/monotonicity, all particle
  kinds deterministic, three-script subtitle rendering, blink range,
  beat detection on a real song and on silence, full render pipeline
  (stitch -> subtitles -> song mux -> vertical) passing QA, static
  video failing QA, every path referenced in SKILL.md exists.

## v2.0.0 — 2026-12-26
- Removed duplicated folder; one clean package structure.
- New mode: Cartoon Lyric Video (2D or 3D TV-cartoon quality, never
  realistic humans) with the owner's locked rules
  (references/cartoon-lyric-video.md).
- New character quality bar from real render defects: fingers and natural
  grips, full walk cycle, expression set, same-direction wind, clean
  transitions, no loop resets (references/character-kit.md).
- Shipped working Python toolkit in code/: easing, particles, shaped
  subtitles, beat detection, character life, render pipeline, QA gates.
  Renders no longer depend on each AI reinventing the machinery.
- Subtitle language follows the song language (Bengali/Hindi/English).
- Fonts bundled in assets/fonts/: owner's NewYorkLarge-Medium.ttf for
  English (exactly as supplied), Galada + HindSiliguri for Bengali,
  Kalam for Hindi.
- New template: templates/lyric-storyboard.md.

## v1.0.0
- Initial instruction-only package: modes, workflow, motion/camera,
  audio, scene kit and render-QA references.
