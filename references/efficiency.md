# Efficiency Rules (v4.6) — full power, fewer tokens

## Routing map: open ONLY what the job needs
| Job | Open | Do NOT open |
|---|---|---|
| Song -> cartoon lyric video | intake-questions, style-system, cartoon-lyric-video, claude-workflow, caption-rhythm | video-editing |
| Edit real footage | video-editing, caption-rhythm, audio | style-system, cartoon-lyric-video, puppet-system |
| Character/puppet work | intake-questions, puppet-system, character-kit | video-editing |
| Story / layered scenes | intake-questions, layered-scene | video-editing |
| Render problems | render-qa, claude-power | everything else |

Switching jobs in the same chat: open the other path then. Files read
once stay in memory — never re-read them in the same chat.

## Run code, don't read it
Normal work: run the module, judge the output. Read code only when
output is wrong or a change is requested, and then only the part needed.

## Plan first, then execute once
Write a 3-5 line plan before building. One correct pass beats two
half passes. Small sample first (one frame / 3 seconds), check it,
then the full render. This is mandatory, not optional.

## Use the engine, never write a renderer (v4.6)
Story/cartoon scenes: write a small scene list for
code/scene_engine.py (references/layered-scene.md). Hand-writing a
renderer burns tens of thousands of tokens and skips QA. Custom
render code only when the engine cannot do the shot — say why first.
Read SKILL.md once per chat; never re-read it. Every render ends
with the automatic QA report; never deliver without showing it.

## Decide from tables, don't deliberate
- Style: ASK at intake (never assume). Style-system auto-pick ONLY after he says "you decide".
- Glass: titles/hooks/busy backgrounds yes; quiet scenes no.
- Captions: caption-rhythm kinds (caption/gap/visual/hook).
- Audio: always audio_prep.ensure_mp3 first, any format.
- Speech: always transcribe yourself; never ask the owner for words.

## Talk less
One-line status updates. Questions only at intake. No long explanations
unless the owner asks. Short replies = more limit left for real work.

## Self-check before asking
Run QA (code/qa_check.py, tests) and fix failures yourself. Ask the
owner only for taste choices, never for things you can verify.
