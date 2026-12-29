# 🎬 Claude Video Studio

![version](https://img.shields.io/badge/version-4.3.0-blue)
![license](https://img.shields.io/badge/license-MIT-green)
![claude](https://img.shields.io/badge/built%20for-Claude-orange)
![stars](https://img.shields.io/github/stars/This-is-Partha/claude-video-studio?style=social)

**Make cartoon lyric videos AND edit real footage — one studio, rendered
entirely in code by Claude, straight from your phone.**

Give Claude this package and say what you want. Claude asks first —
**MAKE** a cartoon lyric video from your song, or **EDIT** a real clip —
then builds **one finished video**: real frame-by-frame animation or a
clean professional edit, your original audio, subtitles in the song's
own language, landscape master + vertical posting version.

> Optimized **only for Claude** (Opus / Sonnet). Chip rule: smaller,
> denser, more powerful — lean instructions, detail on demand, token
> discipline, and every bit of Claude's vision, thinking, and long
> agentic coding put to work. No install, no API keys, no Claude Code —
> it runs in Claude chat from a zip upload.

## 🎨 For makers — cartoon lyric videos

- **Ask first, never assume** — every song needs its own kind of video,
  so Claude asks style / character / motion / format before building.
- **Real animation, no slideshow** — characters walk, blink, wave, and
  emote, with fingered hands and lip-sync to the song. Still-image
  slow-zoom is a failure, not a style.
- **Everything moves** — hair, cloth, plants share one wind; slow,
  smooth transitions; elements rise from behind the character's head.
- **Your song, your language** — original audio overlaid by the
  renderer; Bengali song → Bengali subtitles, Hindi → Devanagari,
  English → English. Karaoke fill subtitles included.
- **Any audio format accepted** — m4a, xHE-AAC, wav, ogg, flac, opus,
  even audio inside a video file. The studio detects the real format
  and converts to MP3 automatically, loudness normalized. You never
  have to convert anything yourself.
- **Character presets + per-song design** — folk, city, elder, child
  presets, or a cast designed for your song's story.

### Nine styles, one per song

| Style | Look | Best for |
|---|---|---|
| 3D clay cartoon | Rounded clay cast, soft light | Story & romantic songs |
| Flat 2D TV cartoon | Bold shapes, bright colors | Lively, folk-pop, fun |
| Puppet 2D | Jointed code-drawn characters | Fast, cute videos |
| Emotion-still | One still character; blink, hair, light & weather move | Sad, love, lofi — the song is the star |
| Silhouette | Shadow figures on a gradient sky | Folk, nostalgic, poetic |
| Watercolor | Soft edges, paper texture | Dreamy, memory songs |
| Neon / lofi | Dark bg, glowing outlines, rain window | Night, lofi, sad-modern |
| Paper-cut | Layered paper shapes, soft shadows | Children's, folk tales |
| Comic panel | Halftone dots, panel borders, bold captions | Fun, pop, story beats |

## ✂️ For editors — real footage

- **Word-level transcription** — every word timed, so cuts land exactly.
- **Silence & filler cutting** — dead air and "umm/uh" removed, 80 ms
  breath pad kept, your words never changed.
- **Kinetic captions** — the spoken word pops and highlights.
- **6 color grades** — cinematic, warm, cool editorial, vivid pop,
  soft pastel, mono.
- **Speed ramps & punch-in zooms** — emphasis where it matters.
- **Background cutout** — subject lifted out, text behind the head.
- **Auto thumbnail + sound design** — best frame picked and titled;
  rain/wind/whoosh ambience mixed under your audio.

## ⚡ Fast by design

Frames pipe straight into ffmpeg (no thousands of PNG files), scenes
render in parallel, draft first then one final pass — measured **2.9x
faster** at identical quality. Self-review + QA gate on every delivery:
Claude renders test frames, *looks* at them, fixes flaws, and must pass
automated QA (freeze detection, duration, resolution, audio) before
delivering. Checkpoint/resume if a long render is interrupted. Drop an updated
zip into the same chat and the studio recognizes the new version by
itself — no need to tell it to update.

## 🚀 How to use

1. Download this repo as a zip (or clone it).
2. Open Claude and upload: the zip + your song/clip + lyrics if making.
3. Paste:

   > Use the attached Claude Video Studio package exactly as written.
   > First ask me: MAKE a cartoon lyric video, or EDIT real footage?
   > Then ask the intake questions and wait for my answers. Build ONE
   > finished video with my original audio, real frame-by-frame
   > animation or a clean edit, subtitles in the song's language.
   > Run QA and frame self-review before delivering.

4. Answer with numbers, get your video. ⭐

## 🔎 What people use this for

AI lyric video maker · cartoon animation skill for Claude · AI music
video generator · animated song video · Bengali / Hindi / English lyric
videos with subtitles · 2D and 3D cartoon characters · emotion-still
lofi videos · silhouette folk-song videos · beat-synced scene changes ·
talking-head video editor · silence and filler removal · kinetic
captions · Claude skill / agent skill · Python + ffmpeg video toolkit.

## 🧰 Inside

- `SKILL.md` — the map: locked rules + routing (progressive disclosure)
- `references/` — intake questions, style system, Claude power map,
  workflow, puppet system, video editing, character quality bar, render QA
- `code/` — tested Python toolkit: easing, particles, 3-script
  subtitles, beat detection, puppet rig, lip-sync, karaoke, kinetic
  captions, transcription, silence/filler cutting, color grades,
  cutout, thumbnail, sound design, fast pipe rendering, QA checker,
  checkpoint/resume
- `recipes/` — lyric video, talking-head edit, emotion-still
- `examples/` — sample prompts & storyboard
- `tests/` — smoke tests
- `assets/fonts/` — subtitle fonts for Bengali, Hindi, English
- `templates/` — storyboard & script templates

## 📌 Locked rules

1. Owner supplies character, song, lyrics — renderer creates all scenery.
2. Original audio overlaid by the renderer; never generated audio.
3. One final stitched video, landscape + vertical (blurred fill, no crop).
4. Editing never changes what the person said.
5. QA failure = fix and re-render, never deliver broken work.

---

*Version 4.3.0 · Built for Claude · MIT License · Made with ❤️ for folk
songs, cartoons, and creators*
