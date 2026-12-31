# Cartoon Lyric Video Mode (2D or 3D cartoon, TV-cartoon quality)

Target look: the cartoons people watch on TV. 2D flat cartoon OR 3D clay-style
cartoon are both welcome. Realistic humans are NOT the target.

## Inputs the owner supplies (only these three)
1. Main character photo(s)
2. The song (their original recording/file)
3. The lyrics

The renderer creates EVERYTHING else itself from the lyrics: moon, sun,
stars, sky, rain, flowers, river, rickshaw, buildings, letters, lanterns.
Never ask the owner to supply scenery.

## Locked rules
- **The owner's original song is overlaid by the renderer.** Never generic
  generated sound, never "add the song yourself in an editor".
- **One final stitched video**, not separate clips or a plan explanation.
- **Everything keeps moving.** No image or frame sits static, even briefly.
  Elements slide/float in and out, drift, bob, fall or sway continuously.
- **Slow, smooth transitions (~3 s).** Elements emerge from behind the
  character's head and rise. Fast corner pop-ins are rejected.
- **Scenes change with the lyrics.** Each lyric line gets its own visual
  idea; scene cuts snap to the song's beat (code/beat_detect.py).
- **Subtitle language follows the song language.** Bengali song -> Bengali
  subtitles, Hindi song -> Hindi, English song -> English. Never force one
  language for every song. Owner may explicitly override the script.
- **Subtitle style:** yellow (255,217,59) handwritten, black stroke,
  bottom-centre, rendered as PNG with proper shaping (code/subtitles.py).
  English uses the owner's font: assets/fonts/NewYorkLarge-Medium.ttf,
  exactly as supplied, never substituted.
- **Character fidelity:** the owner's character stays recognisably the same
  person in every scene; a supplied girl/boy character is never replaced
  with an AI-generated stranger.
- **Deliver the format(s) chosen at intake** (vertical, landscape, or
  both). Blurred-background fill only when converting a landscape
  master to vertical — never centre crop.

## Scene recipe (per lyric line)
1. Background that matches the line's mood (sunset riverbank, night sky,
   sunflower field, memory frames, rose scene...).
2. Character alive: blink, hair sway, breathing bob (code/character.py).
3. One hero element emerging slowly from behind the head.
4. Particle layer (petals/stars/rain/lanterns) for depth (code/particles.py).
5. Parallax: background drifts slower than foreground.
6. Subtitle for the line, timed to the singing.

## Timing
- Estimate per-line timing from the song, then snap scene boundaries to
  detected beats. A line's hero element finishes arriving ON its key word.
- Total duration equals the song duration exactly (QA gate).
