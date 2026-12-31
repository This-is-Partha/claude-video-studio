# 🎬 Claude Video Studio

![version](https://img.shields.io/badge/version-4.6.2-blue)
![license](https://img.shields.io/badge/license-MIT-green)
![claude](https://img.shields.io/badge/built%20for-Claude-orange)
![stars](https://img.shields.io/github/stars/This-is-Partha/claude-video-studio?style=social)

**Make cartoon lyric videos AND edit real footage — one studio, rendered
entirely in code by Claude, straight from your phone.**

Give Claude this package and say what you want. Claude asks first —
**MAKE** a cartoon lyric video from your song, or **EDIT** a real clip —
then builds **one finished video**: real frame-by-frame animation or a
clean professional edit, your original audio, subtitles in the song's
own language, in the format(s) you choose at intake.

> Optimized **only for Claude** (Opus / Sonnet). Chip rule: smaller,
> denser, more powerful — lean instructions, detail on demand, token
> discipline, and every bit of Claude's vision, thinking, and long
> agentic coding put to work. No install, no API keys, no Claude Code —
> it runs in Claude chat from a zip upload.

## 🎨 For makers — cartoon lyric videos

- **Ask first, never assume** — every song and story needs its own kind
  of video, so Claude always asks style (2D / 3D / puppet / …) /
  character / motion / format before building — even when you give the
  story or audio first.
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
- **Scene engine: a scene list in, a video out (v4.6)** — Claude writes
  a small declarative scene list (scene, duration, caption, cast
  actions) instead of a whole renderer, so far fewer tokens burn.
  12 ready layered scenes (room, balcony, forest, river, city, dining,
  rooftop, farm, rain, night, field, beach) with parallax depth,
  distance blur, camera pan/zoom, and a character library that keeps
  the same cast identical in every scene. Fingered hands and
  ratio-locked anatomy at every scale — close-ups never grow giant
  legs. The same list renders vertical + landscape, 30 or 60 fps.
- **Automatic QA on every render (v4.6)** — caption overflow, cast out
  of frame, frozen stretches, duration/resolution/audio are checked
  and reported before delivery; a failing render is fixed, never
  shipped. Plan-first + test-frame discipline is locked in.
- **One consistent rulebook (v4.6.2)** — intake, fps/format defaults
  (30 fps, 720x1280/1280x720; 60 fps/1080p on request), caption-script
  and delivery rules unified across every file; no contradictory
  shortcuts left.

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
- **Token-efficient by design** — a routing map so Claude opens only
  the files the job needs, runs code instead of reading it, plans
  first, samples small, decides from tables and talks in one-liners.
  Full power, far fewer tokens burned, limits last much longer.
- **Glass captions + caption rhythm** — frosted-glass panels for
  titles and hook lines (used with judgment, not every line); captions
  in 3-5 word beats with gaps, visual beats shown as pictures, key
  words highlighted. Thousands of words never become a wall of text.
- **Auto thumbnail + sound design** — best frame picked and titled;
  rain/wind/whoosh ambience mixed under your audio.

## ⚡ Fast by design

Frames pipe straight into ffmpeg (no thousands of PNG files), scenes
render in parallel, draft first then one final pass — measured **2.9x
faster** at identical quality. Self-review + QA gate on every delivery:
Claude renders test frames, *looks* at them, fixes flaws, and must pass
automated QA (freeze detection, duration, resolution, audio) before
delivering. Checkpoint/resume if a long render is interrupted, and an incremental
scene cache so a small change re-renders only the changed scene. Drop an updated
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
- `references/` — intake questions, style system, efficiency routing,
  layered-scene guide, caption rhythm, Claude power map, workflow,
  puppet system, video editing, character quality bar, render QA,
  guide for Claude, audio, motion/camera, scene kit, idea/script
- `code/` — tested Python toolkit: scene engine + layered scene
  painter, easing, particles, 3-script subtitles, beat detection,
  puppet rig, lip-sync, karaoke, kinetic captions, transcription,
  silence/filler cutting, color grades, cutout, thumbnail, sound
  design, fast pipe rendering, QA checker, checkpoint/resume
- `recipes/` — lyric video, talking-head edit, emotion-still, rooftop chase
- `examples/` — sample prompts, storyboard & a copy-ready scene list
- `tests/` — smoke tests
- `assets/fonts/` — subtitle fonts for Bengali, Hindi, English
- `templates/` — storyboard & script templates

## 📌 Locked rules

1. Owner supplies character, song, lyrics — renderer creates all scenery.
2. Original audio overlaid by the renderer; never generated audio.
3. One final stitched video in the format(s) chosen at intake
   (blurred fill only when converting landscape to vertical, no crop).
4. Editing never changes what the person said.
5. QA failure = fix and re-render, never deliver broken work.

---

*Version 4.6.2 · Built for Claude · MIT License · Made with ❤️ for folk
songs, cartoons, and creators*
