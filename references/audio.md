# Audio: 3 Routes + Sync + Mix

## The 3 options (always offer all three)
1. **AI TTS (fastest):** generate voiceover in-sandbox with a natural TTS
   voice in the chosen language. Never robotic system voices (espeak/beeps).
2. **ElevenLabs / external handoff:** deliver the clean script in one
   copy-paste block + voice direction note (age, tone, pace, emotion per
   section) + recommended settings (stability/similarity/style ranges).
   STOP and wait for the user to upload the MP3/WAV.
3. **User voice upload:** user records; clean it (denoise, de-ess light,
   loudness normalize) without changing their voice character.

## Word timing sync (mandatory before build)
- Transcribe/align the final audio to word timestamps (Whisper-class aligner
  or TTS word boundaries). Output `words.json`: [{word, startMs, endMs}].
- Every visual action beat keys off a word frame:
  `beatFrame = round(startMs/1000*fps) - leadFrames` (action lands just
  before its word). Captions group 1-5 words per beat from the same data.
- Lip-sync (characters): derive mouth-open amount per frame from audio
  amplitude/phoneme timing at render fps; store `lipsync.json`.

## Mix rules
- Voice is king: music bed ducked -14 to -18 dB under speech (sidechain or
  manual gain automation from word timings), ambience lower still.
- SFX synced to action beats: whoosh (transitions), thud (landings),
  tick (reveals), heartbeat/drone (horror), riser before payoff.
- Master loudness **-14 LUFS** integrated, true peak <= -1 dBTP.
- Music visual mode: beat grid from audio onset detection; particles/camera
  pulse on beats, lyrics word-by-word or line-by-line with smooth fade.
