# 🎬 Claude Video Studio

**Turn any song into a finished cartoon lyric video — rendered entirely in code by Claude.**

Give Claude this package, your song, your lyrics, and a character photo.
Claude asks which style you want, then builds **one finished video**:
real frame-by-frame animation, your original song overlaid, subtitles in
the song's own language, landscape master + vertical posting version.

> Optimized **only for Claude** (Opus / Sonnet). Chip rule: smaller,
> denser, more powerful — lean instructions, detail on demand, token
> discipline, and every bit of Claude's vision, thinking, and long
> agentic coding put to work.

## ✨ Why it works

- **Ask first, never assume** — every song needs its own kind of video,
  so Claude asks style / character / motion / format before building.
- **Real animation, no slideshow** — characters walk, blink, wave, and
  emote. Still-image slow-zoom is a failure, not a style.
- **Everything moves** — hair, cloth, plants share one wind; slow,
  smooth transitions; elements rise from behind the character's head.
- **Your song, your language** — original audio overlaid by the
  renderer; Bengali song → Bengali subtitles, Hindi → Devanagari,
  English → English.
- **Self-review + QA gate** — Claude renders test frames, *looks* at
  them, fixes flaws, and must pass automated QA (freeze detection,
  duration, resolution, audio) before delivering.

## 🎨 Six styles, one per song

| Style | Look | Best for |
|---|---|---|
| 3D clay cartoon | Rounded clay cast, soft light | Story & romantic songs |
| Flat 2D TV cartoon | Bold shapes, bright colors | Lively, folk-pop, fun |
| Puppet 2D | Jointed code-drawn characters | Fast, cute videos |
| Emotion-still | One still character; blink, hair, light & weather move | Sad, love, lofi — the song is the star |
| Silhouette | Shadow figures on a gradient sky | Folk, nostalgic, poetic |
| Watercolor | Soft edges, paper texture | Dreamy, memory songs |

Character and motion are designed **per song** — outfit, companion, and
tempo-matched movement (beat detection included).

## 🚀 How to use

1. Download this repo as a zip (or clone it).
2. Open Claude and upload: the zip + your song + lyrics + character photo.
3. Paste:

   > Use the attached Claude Video Studio package exactly as written.
   > First, ask me the intake questions (style, character, motion,
   > format) and wait for my answers. Then build ONE finished cartoon
   > lyric video with my original song overlaid, real frame-by-frame
   > animation, everything moving, subtitles in the song's language.
   > Run QA and frame self-review before delivering.

4. Answer with numbers, get your video. ⭐

## 🧰 Inside

- `SKILL.md` — the map: locked rules + routing (progressive disclosure)
- `references/` — intake questions, style system, Claude power map,
  workflow, puppet system, character quality bar, render QA
- `code/` — tested Python toolkit: easing, particles (petals, rain,
  stars, lanterns…), 3-script subtitles, beat detection, character
  blink/hair, jointed puppet rig, render pipeline, QA checker,
  contact-sheet self-review, checkpoint/resume
- `assets/fonts/` — subtitle fonts for Bengali, Hindi, English
- `templates/` — storyboard & script templates

## 📌 Locked rules

1. Owner supplies character, song, lyrics — renderer creates all scenery.
2. Original song overlaid by the renderer; never generated audio.
3. One final stitched video, landscape + vertical (blurred fill, no crop).
4. QA failure = fix and re-render, never deliver broken work.

## 🔎 What people use this for

An AI lyric video maker and cartoon animation skill for Claude:
AI music video generator, animated song video, Bengali / Hindi /
English lyric videos with subtitles, 2D and 3D cartoon characters,
emotion-still lofi videos, silhouette folk-song videos, and
beat-synced scene changes — a Claude skill / agent skill package
with a tested Python + ffmpeg render toolkit.

---

*Version 4.0.0 · Built for Claude · Made with ❤️ for folk songs and cartoons*
