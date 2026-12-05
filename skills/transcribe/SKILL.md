---
name: transcribe
description: Make a word-timed transcript (words.json, segments.json, transcript.txt) of a long local video, in English, Hindi or Hinglish. Use before captions, silence trimming, chapters or picking shorts, or when the user asks for a transcript.
---

# Transcribe

`python3 scripts/transcribe.py "<video>" --lang <hi|en|auto> [--model small]`

Reads `<video>_work/audio.wav` if `long-video-prep` made it. Writes `words.json`, `segments.json` and `transcript.txt` to the same work folder. It saves as it goes: if it stops (laptop sleep, closed lid), run the same command again and it continues.

## Choosing settings
- Hinglish or Hindi: `--lang hi --model medium` (or `large-v3` if the computer has a GPU / Apple Silicon). `small` mishears Hinglish often.
- English: `--lang en --model small` is fine.
- Time: on a laptop CPU, `small` takes roughly 0.3 to 0.6x the video length; `medium` about 1x. Tell the user before starting a 20-minute job.

## After it runs: tidy the words
Open `words.json` and fix, keeping every `s`/`e` as is:
- Names, brands, gym terms and numbers whisper got wrong (ask the user when unsure).
- Hinglish: Hindi words in Devanagari, English words in English (e.g. "ये exercise आपके lats को hit करती है"). Whisper often writes Hindi in Latin letters or translates; fix it.
- Do not split or merge words without fixing their times.

## Timing accuracy
Whisper word times can drift 0.2 to 0.5 s, more on music or fast Hinglish. For captions on short reels where timing must be exact, check onsets against the waveform (see `hinglish-fitness-reel`). For long-form SRT captions, whisper timing is good enough.

## Format (shared by every skill in this repo)
`words.json`: `[{"w": "Hello", "s": 0.21, "e": 0.48}, ...]`. Optional flags other skills add: `"k": true` key word, `"br": true` line break after this word.
