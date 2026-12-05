---
name: 142-reel-music-tight-50ms-ducking
description: "Skill 142: Word-accurate music ducking: the music dips under every spoken phrase with 50 ms ramps (from the word timestamps) and swells back in the gaps, so music stays loud but never fights the voice. Use when the user says skill 142, 'reel-music-tight-50ms-ducking', or asks to music ducking, duck music, lower music when talking, background music."
id: "142"
category: reel
roll_type: sound
dependencies: ["ffmpeg"]
trigger_keywords: ["music ducking", "duck music", "lower music when talking", "background music"]
---

# 142 · Reel Music Tight 50Ms Ducking

**short-form reel (9:16)** · sound · pipeline stage 90 · output: video

## Purpose & visual effect
Word-accurate music ducking: the music dips under every spoken phrase with 50 ms ramps (from the word timestamps) and swells back in the gaps, so music stays loud but never fights the voice.

## When to use
Talking reels with music; better than a compressor for fast speech.

## When to skip
Long-form (use 017).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_142.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `music` | `` | music track (required) |
| `music_db` | `-14.0` | music level in the gaps |
| `duck_db` | `-12.0` | extra dip under speech |
| `ramp_ms` | `50` | ramp length |
| `hold_ms` | `180` | stay ducked across gaps shorter than this |
| `start` | `0.0` | start point in the music (s) |

## Quick prompt usage
- By number: "Apply skill 142"
- With overrides: "Apply skill 142 with music="
- Example: "Apply skill 142 with music=track.mp3 duck_db=-15"
- In a recipe: "Edit this video using skills 004, 015, 142" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

