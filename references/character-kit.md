# Character Kit: TV-Cartoon Quality Bar (2D and 3D)

These rules exist because real renders failed them. Each one is a QA gate,
not a suggestion.

## Hands and props
- Hands have fingers. Ball/mitten hands are a defect.
- Grips look natural: fingers wrap the book, paper, rose stem or hand being
  held. A prop floating against a fist is a defect.
- Props have weight: paper flutters, a book tilts, a bag swings slightly
  with each step.

## Walk and body motion
- Full walk cycle: legs stride, arms swing opposite, body bobs twice per
  stride (code/character.py walk_bob), feet contact the ground.
- Gliding/floating while "walking" is a defect.
- Standing characters breathe and sway gently; nobody is a statue.

## Face and expression
- Expression set: neutral, smile, shy (blush + eyes down), surprised,
  sad, laugh, eyes-closed contentment.
- Expressions change ON the story/lyric beat, never randomly, and ease
  between poses over ~6 frames instead of snapping.
- Blink naturally with irregular intervals, occasional double-blink
  (code/character.py blink_amount).

## Hair and cloth
- Hair and clothes move in fan-wind: visible flowing, not a light sway.
- Everything in the scene moves in the SAME wind direction: hair, plants,
  dress, curtains. Opposite directions look like a rewind and are banned.
- Motion is continuous and one-directional; no 10-second loop resets where
  a pose visibly jumps back to the start.

## Scene transitions
- Clean cuts or covered transitions (petals sweep, light bloom, lantern
  pass). Ghosting, where two scenes show through each other mid-dissolve,
  is a defect.
- Never the same camera angle twice in a row; vary distance and height.

## Consistency
- Same face, hair, outfit and palette for a character across every scene
  and every video in a series (character DNA seed).
- When the owner supplies a character photo, that character is used as-is;
  never swapped for a generated lookalike.

## Final check before delivery
Extract frames at 25%, 50%, 75% and eyeball: hands, feet contact,
expression, subtitle position, character identity. Then run
code/qa_check.py. Any defect: fix that segment only, re-stitch, re-check.
Never claim a fix is verified until the owner confirms it looks right.
