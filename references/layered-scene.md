# Layered Scene Engine (v4.6) — scene list in, video out

**Rule: use the engine, do not write a new renderer.** A hand-written
renderer costs tens of thousands of tokens and skips QA. Write a small
scene list instead; `code/scene_engine.py` does the rest. Only write
custom render code when the engine truly cannot do the shot — and say
why in one line before doing it.

## Workflow (mandatory order)
1. 3-5 line plan (story beats, format, fps, audio).
2. Write the scene list JSON (copy `examples/scene-list.json` shape).
3. Test frame first: `python code/scene_engine.py spec.json --test-frame f.png`
   LOOK at it. Fix the list, not code.
4. Full render: `python code/scene_engine.py spec.json --format both
   --fps 30 --audio song.mp3 --out-prefix video`
5. QA runs automatically and prints its report. **Never deliver without
   the QA report.** QA FAIL = fix the list and re-render.

## Scene list format (keep it this small)
```json
{"characters": {"ari": {"preset": "folk_boy"},
                "nila": {"shirt": [240,120,160], "hair_style": "long"}},
 "scenes": [
  {"scene": "room", "dur": 3, "caption": "Good morning!",
   "camera": {"zoom": [1.0, 1.15]},
   "cast": [{"who": "ari", "x": 0.42, "action": "wave", "expr": "smile"}]},
  {"scene": "field", "dur": 4, "caption": "Let us go",
   "particles": "petals", "camera": {"pan": [-0.04, 0.04]},
   "cast": [{"who": "ari", "from": 0.15, "to": 0.6, "action": "walk"}]}]}
```

- **characters**: define once, identical every scene. `preset`:
  folk_boy, folk_girl, city_boy, city_girl, elder, child. Or override
  `skin/hair/shirt/pants` as [r,g,b], `hair_style` short|long.
- **scene**: room, balcony, forest, river, city, dining, rooftop, farm,
  rain, night, field, beach. Layered parallax + distance blur built in.
- **dur**: seconds. **caption**: subtitle line (language follows the
  song; auto-fits, never overflows). Omit for no caption.
- **camera**: `pan`/`tilt` [from,to] in frame fractions, `zoom` [from,to]
  up to 1.25. Eased automatically.
- **particles**: petals, stars, rain, lanterns, fireflies, snow.
- **cast entry**: `who`, `x` (0..1 resting spot) or `from`/`to` (walk
  across), `action`: idle, walk, run, wave, hold, sit, jump, dance;
  `expr`: smile, laugh, shy, sad, surprised, eyes_closed, neutral;
  `height`: fraction of frame height (default 0.52, close-up max 1.6 —
  proportions are ratio-locked, legs never balloon); `facing`: 1 or -1.

## Format & fps (ask at intake, never assume)
Vertical 720x1280, landscape 1280x720, or both from the SAME list.
30 fps default; 60 when the owner asks or action is fast. One list,
every format — never rebuild the video per format.

## Anatomy guarantee
Hands always have 4 fingers + thumb; head/torso/leg/arm ratios are
locked in code/puppet.py PROPORTIONS at every scale, close-ups included.
If a frame still looks wrong, it is a scene-list choice (height/x),
not anatomy — fix the list.
