---
name: hinglish-fitness-reel
description: My editing style for Hinglish gym/fitness talking reels (vertical, 30 to 90 s): voice-timed 3D captions, tight pauses, punch-ins, clean graphics that never cover a face, original voice level, quiet SFX. Use when I send a vertical gym/coaching clip or a short cut from a long video and want it Instagram-ready.
---

# Hinglish fitness reel (my style)

Use with the other skills in this repo: `transcribe` -> `silence-trim` -> graphics + captions -> `loudness` -> `export-presets --preset reel`. For long videos, cut the reel out first with `shorts-from-long`.

## What I like (style rules)
- **Footage stays original.** No blur, vignette, particles or colour grade unless I ask.
- **Captions: 3D extruded, not sticker/pop styles.** Bold sans (Poppins Bold ~80 px on 1080x1920), white face, dark grey extrusion (~9 px), thin dark outline, soft ground shadow, light top sheen. One key word per line in gold (face `#FFCD28`, orange-brown extrusion). Words rise/pop in one by one as spoken, centred around y ≈ 1395 of 1920. Active-word variant when asked: spoken word electric yellow `#FFE600`, centred at y ≈ 0.76 (inside the 72-82% safe band).
- **Script:** Hindi words in Devanagari, English words in English.
- **No arrows** by default. If a brief asks for them, they must be attached to a tracked point (wrist, strap, grip), never floating.
- **No clutter.** One graphic at a time; every graphic tied to a shot ends at the next cut.
- **Never cover a face.** Cards and ending text go below the face (card centre ≈ y 1000, ending text ≈ y 1010, "SAVE THIS REEL" ≈ y 1215). Headline cards that push the person down are better than boxes over the top of the frame.
- **Big keyword behind me** (optional, when a person mask is available): one huge condensed word (WRIST, PULL, TIGHT...) in free background beside the head, composited behind the person, ending at the cut.
- **Callout badges** only when asked: dark glass pill, yellow border, white + yellow text, flicker-in, between face and captions (y 0.50-0.665).
- **Equipment adjustments** (pins, straps, seat): punch in 1.6-1.85x on the hands, face still in frame.

## Pace
- `silence-trim plan --min-gap 0.28 --keep-gap 0.2` (cut in silence only, tiny audio fades).
- Punch-ins of 106-114% every 5-7 s; a slow 100-106% push on demos; one whip/slide transition at a shot change at most.
- Ending: freeze + quick zoom-out punch and big text (e.g. FEEL THE DEEP STRETCH / SAVE THIS REEL) so it loops.

## Audio
- My voice stays at its ORIGINAL level and dynamics: no compressor, no denoise, no loudnorm (`loudness fix --mode natural` only if the whole clip is too quiet). I dislike a loud, squashed voice.
- SFX very quiet (≈ -24 dB): soft pops, whooshes, mechanical clicks on graphic entrances. No alert beeps.
- Music only if asked: quiet bed ducked ~10 dB under speech.

## Caption timing (most important)
Captions must land on the voice. Never spread words evenly and never trust a pasted transcript's timestamps (both drifted 0.5-1.7 s before).
1. Get word times from `transcribe --lang hi --model medium` on the final cut.
2. Verify: render a spectrogram of the cut audio with word onsets drawn on it (`ffmpeg -i cut.wav -lavfi showspectrumpic=s=1600x400 spec.png`, then mark onsets with PIL) and look at every panel; fix any word that starts before/after its sound.
3. On screen: each word appears 0.04 s before its onset; a line stays until the next line starts (no blank gaps); the old line's fade never overlaps the new line.

## Output
1080x1920, 60 fps, H.264 ≈ 19-20 Mbps, AAC 320k (`export-presets --preset reel`). Keeps a 30 s reel under ~70 MB.

## Before delivering
Contact sheet of a frame every 0.5 s (`ffmpeg -i out.mp4 -vf "fps=2,scale=270:-1,tile=6x5" sheet_%02d.png`): nothing on any face, captions readable, no stray graphics, every graphic ends at its cut. Compare loudness with the source (`loudness measure`).

## Optional extras
If the separately installed `effects` skill is available, its looks that fit this style are: reject-stamp, split-headline, checklist, tape-label, lean-in, locked-on. That skill is not part of this repo.
