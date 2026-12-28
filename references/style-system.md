# Style System (v3.0 — every song, its own video)

One mould for every song makes videos boring. Style, character, and
motion are chosen per song — by the owner at intake
(references/intake-questions.md), or by Claude from song analysis when
the owner says "you decide".

## Style profiles

| Style | Look | Fits |
|---|---|---|
| 3D clay cartoon | Rounded clay characters, soft light, real walk/act | Story songs, romantic narrative |
| Flat 2D TV cartoon | Bold shapes, bright colors, squash-and-stretch | Lively, funny, folk-pop |
| Puppet 2D | Jointed code/puppet.py characters | Fast turnaround, cute songs |
| Emotion-still | One still character; blink, hair, breath, light/weather/particles move; subtitles carry lyrics | Sad, love, lofi, devotional — song is the star |
| Silhouette | Black shadow figures on gradient sky (sunset/moon) | Folk, nostalgic, poetic |
| Watercolor | Soft edges, paper texture, gentle color bleed | Dreamy, memory, childhood |
| Neon / lofi | Dark background, glowing outlines, rain window, city night | Night, lofi, sad-modern |
| Paper-cut | Layered paper shapes, soft drop shadows, flat depth | Children's songs, folk tales |
| Comic panel | Halftone dots, panel borders, bold caption boxes | Fun, pop, story beats |

## Character per song

- New song = new character unless owner says reuse: outfit, hair, age,
  companion (alone / couple / friends) follow the song's story.
- Folk song: panjabi/saree, village props. Modern song: casual clothes,
  city props. Sad song: often one character alone.
- Owner-supplied character/photo always wins over generated cast.
- Identity lock within one video (references/puppet-system.md); across
  videos, variety is desired — do not reuse the same face by default.

## Motion per song

Measure tempo (code/beat_detect.py) and read lyric emotion:
- Slow/emotional (<90 BPM, longing lyrics): slow camera, gentle sway,
  long dissolves, emotion-still or silhouette often best.
- Lively (110+ BPM, joyful): beat-synced bounces, faster scene changes,
  elements pop on beats (still smooth, never harsh).
- Dramatic (big dynamic swings): large camera moves, light changes on
  chorus, scene change per line.
- Almost-still: only blink/hair/light/particles; subtitle timing exact.

## Auto-pick guide (owner said "you decide")

1. Sad/lofi/devotional or very slow -> Emotion-still, alone character,
   almost-still motion.
2. Folk/traditional -> Silhouette or Flat 2D, traditional outfit,
   beat-lively motion.
3. Romantic story lyrics -> 3D clay, couple, slow-emotional motion.
4. Fun/children/pop -> Flat 2D, Puppet, Paper-cut or Comic panel,
   bright cast, lively motion.
5. Night/lofi/modern sad -> Neon / lofi, rain window, slow motion.
State the pick in one line, then build. Owner can override anytime.
