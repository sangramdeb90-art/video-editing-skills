---
name: loudness
description: Measure and fix the voice loudness of a video (YouTube/Instagram -14 LUFS) while keeping the speaker's natural dynamics. Copies the video stream, so it is fast on long files. Use when the user says the audio is too quiet/loud/uneven, or as the last audio step before export.
---

# Loudness

1. `python3 scripts/loudness.py measure "<video>"` and tell the user the number in plain words ("about 6 dB quieter than YouTube's level").
2. `python3 scripts/loudness.py fix "<video>"` -> `<video-name>_level.mp4`.

## Choices
- Default `--mode natural`: one fixed gain + a peak limiter. The voice sounds like the original, just at the right level. **Use this unless there's a reason not to**: the user dislikes a loud, compressed, squashed voice.
- `--mode even`: evens out loud and quiet parts. Only when the level clearly jumps around (speaker walks away from the mic, two people at different distances).
- `--rumble`: AC hum / traffic / handling rumble below 70 Hz.
- `--target -16` for podcasts.

## Rules
- No compressor, no noise reduction, no loudnorm on the voice unless the user asks. If the room noise is bad, say so and ask before denoising (`afftdn` makes voices sound underwater when overused).
- Music beds (if any) sit 10+ dB under the voice. SFX quiet (about -24 dB).
- Measure again after any mix and report before/after.
