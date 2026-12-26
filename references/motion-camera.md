# Motion & Cinematic Camera + Smart Director

## Smart director storyboard (Step 5)
Map EVERY sentence to a shot. Output a table: time, spoken line, scene,
camera move, action beat, SFX. Rules:
- New action beat every 2-4s; 15-25 distinct shots per 2 minutes.
- Shot mix: ~70% wide/medium acting or build-up, ~20% prop/detail inserts,
  ~10% close-up reaction / VFX payoff.
- Never same angle twice in a row; vary distance AND height.
- Vertical 9:16: horizontal FOV is narrow (~23 deg at fov 40); subject W
  metres wide needs camera ~2.5xW away; shoot long subjects 3/4 angle so
  length runs into depth.

## Camera moves (metre space, slow drifts interpolated across the shot)
- Dolly in/out, orbit arc (15-40 deg), crane up/down, tracking follow,
  push-in on payoff, handheld micro-shake (horror, subtle), whip pan only
  on hard transitions, static lock-off for dread/tension beats.
- Camera never clips walls; keep >= 3x room/tube width from cutaways.

## Motion timing
- Fixed timestep simulation (see render-qa.md); all animation is a pure
  function of frame number — deterministic, seekable, fps-exact.
- Gesture: move finishes ON its word frame, starts 4-6 frames earlier
  (scaled by fps: lead = round(0.13*fps)); then holds dead still.
- Easing: easeOut cubic-bezier(0.2,0.9,0.3,1) for arrivals,
  easeInOut (0.6,0,0.3,1) for camera, slight overshoot (easeBack) for
  parts landing with snap. Springs for UI/tags/characters.
- Build-up props: drop-in with spring overshoot, pipes/tubes draw along
  path with flow arrows, counters roll to payoff number.
- Horror: flicker, swinging lantern, door creep, jumpscare shake + 1.5s
  black silence on major scares (sparingly).
- Music: beat-synced scale/pulse, lyric fade continuous per word,
  camera orbit speed follows energy curve.
