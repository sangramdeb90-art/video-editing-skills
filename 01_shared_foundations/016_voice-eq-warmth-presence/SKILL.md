---
name: 016-voice-eq-warmth-presence
description: "Skill 016: Broadcast vocal EQ: high-pass at 80 Hz, +warmth around 200 Hz, -mud at 400 Hz, +clarity at 4 kHz, gentle de-ess. Use when the user says skill 016, 'voice-eq-warmth-presence', or asks to voice eq, make voice warmer, clear voice, broadcast voice."
id: "016"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["voice eq", "make voice warmer", "clear voice", "broadcast voice"]
---

# 016 · Voice Eq Warmth Presence

**shared foundation** · audio · pipeline stage 41 · output: video

## Purpose & visual effect
Broadcast vocal EQ: high-pass at 80 Hz, +warmth around 200 Hz, -mud at 400 Hz, +clarity at 4 kHz, gentle de-ess. No compression by default (keeps the voice natural).

## When to use
Lavalier/phone mics that sound thin or boxy; voice-overs.

## When to skip
Already-processed audio; music.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_016.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `warmth_db` | `2.0` | boost at 200 Hz |
| `mud_db` | `-2.0` | cut at 400 Hz |
| `presence_db` | `3.0` | boost at 4 kHz |
| `deess` | `True` | tame harsh s/sh |
| `compress` | `False` | add a gentle 2:1 compressor |

## Quick prompt usage
- By number: "Apply skill 016"
- With overrides: "Apply skill 016 with warmth_db=2.0"
- Example: "Apply skill 016 with presence_db=4"
- In a recipe: "Edit this video using skills 004, 015, 016" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Science-Backed YouTube

