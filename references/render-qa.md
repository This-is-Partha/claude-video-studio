# Stable FPS (30 default, 60 on request), Render Pipeline, QA Gates

## FPS stability rules
- **Fixed timestep:** simulation advances in exact 1/fps steps; render frame
  N is a pure function of N. No wall-clock delta in animation math.
- **Frame budget (preview):** 33.3ms at 30fps, 16.6ms at 60fps. Budget:
  draw calls <= 150, triangles <= 1.5M, shadow map 2048, post passes
  capped (AO+DOF+bloom+grade max).
- **Auto quality scaling (preview):** if frame time exceeds budget for
  30 consecutive frames, step down in order: pixelRatio, particle count,
  shadow size, DOF off, AO radius. Step back up when headroom returns.
  Final offline render always uses full quality — fps there is exact.
- Instancing for repeated props/particles; texture atlas where possible;
  no per-frame allocations in the render loop; precompute paths/curves.

## Render pipeline
- Headless Chromium/WebGL frame capture or direct canvas capture ->
  FFmpeg pipe (raw frames, no intermediate PNGs for long videos).
- Under 3 min: single pass. Over 3 min: render in ~2 min parts with
  identical seed/style, merge losslessly (concat demuxer).
- Encode: H.264, CRF 16-18, preset slow, yuv420p, AAC 192k, faststart.
  Default 720x1280 vertical / 1280x720 landscape at 30 fps;
  1080p and/or 60 fps on request or for fast action.
- Deliver: MP4 + thumbnail (best payoff frame, graded) + .srt subtitles
  from word timings + script file.

## QA gates (all must pass before delivery)
1. Contact sheet: extract frames every 2s + every payoff; eyeball for
   black frames, clipping, blown highlights, tofu boxes in text.
2. Freeze detect: ffmpeg freezedetect — no freeze > 4s except intentional
   dread lock-off with moving particles/light.
3. Black detect: blackdetect — only intentional scare/title cards.
4. Audio: loudness -14 LUFS, no clipping, voice intelligible over bed.
5. Sync spot-check: first, middle, last caption vs spoken word.
6. FPS: rendered file frame count == duration x fps (exact), no dupes.
