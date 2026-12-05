---
name: chapters
description: Plan chapters, titles, description and highlight moments for a long video from its transcript, then write YouTube chapter text, embed chapters in the MP4, or split it into parts. Use when the user asks for chapters, timestamps, a title/description, or which moments are best for shorts.
---

# Chapters, titles and highlights

Needs `transcript.txt` + `segments.json` from `transcribe` (use the trimmed timeline if the video was trimmed).

## 1. Read and plan (Claude does this, no script)
Read the whole `transcript.txt`. Then write, in the work folder:

**`chapters.json`**: 5 to 12 chapters for a 20-minute video, each at least 30 s, starting where the topic actually changes (at the first word of that sentence in `segments.json`). Titles: 2 to 6 words, specific and in the video's language ("Grip width for lats", not "Part 2"). First chapter at 0 ("Intro" or the hook topic).

**`highlights.json`**: 3 to 8 moments that work alone as 30 to 60 s vertical shorts:
```json
[{"s": 312.4, "e": 361.0, "hook": "Your rows are working your arms, not your back", "why": "clear mistake + fix, strong first line"}]
```
A good highlight starts on a strong first sentence (claim, question, number, mistake), needs no earlier context, and ends on a complete thought. Start/end on word boundaries from `words.json`.

**Titles and description**: 5 title options (under 60 characters, the main keyword early, no clickbait the video doesn't deliver), a 2 to 3 line description, and the chapter block.

Show the user the chapter list and the highlight list (time + hook) before rendering anything from them.

## 2. Use them
- YouTube description block: `python3 scripts/chapters.py text <work>/chapters.json`
- Chapters inside the MP4 (show in players like VLC/QuickTime): `python3 scripts/chapters.py embed "<video>" <work>/chapters.json`
- One file per chapter: `python3 scripts/chapters.py split "<video>" <work>/chapters.json` (stream copy, so cuts snap to the nearest keyframe; for frame-exact parts re-encode with `shorts-from-long --no-crop`)
- Highlights -> `shorts-from-long`.
