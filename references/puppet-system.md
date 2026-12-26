# Character Puppet System (v2.1)

Build each character ONCE as a jointed puppet (`code/puppet.py`), then pose
it per scene. This kills the classic defects: ball hands, stiff glide-walk,
identity drift between scenes.

## Rig
- Joints: hip -> torso -> neck -> head; shoulder -> elbow -> wrist -> hand
  (palm + 4 fingers + thumb, always drawn); hip -> knee -> ankle -> foot.
- Proportions: head ~1/4.5 of height for cute TV-cartoon look; adjust per
  character (child bigger head, adult smaller).
- Identity lock: skin tone, hair style/color, outfit colors, accessories
  (bag, scarf) defined once in the character spec and reused every scene.

## Motion rules
- Walk cycle: legs swing opposite, knees bend on lift, arms counter-swing,
  body bobs twice per cycle, feet plant (no skating). `puppet.walk_pose`.
- Idle: breathing (torso scale 1±0.01), weight shift, blink with irregular
  intervals + occasional double-blink (`code/character.py`), hair sway in
  the scene's single wind direction.
- Gestures: wave, hold book/paper with fingers wrapped on the edge,
  reach, point — pose helpers in `puppet.py`; ease in/out, never snap.
- Expressions: neutral, smile, shy, surprised, sad, laugh, eyes_closed.
  Change expression on lyric emotion, hold at least 0.8s.

## Quality gate (view test frames, references/claude-workflow.md)
- Fingers visible and grips believable at final resolution.
- No limb bends backward; elbows/knees only their natural way.
- Head stays attached through every pose; hair follows head.
- Same character recognizably identical in first and last scene.
