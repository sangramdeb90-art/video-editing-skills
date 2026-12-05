---
name: 017-audio-ducking-auto-sidechain
description: "Skill 017: Adds a music bed that automatically dips under your voice (sidechain) and swells back in the gaps. Use when the user says skill 017, 'audio-ducking-auto-sidechain', or asks to add music, duck music, sidechain, background music."
id: "017"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["add music", "duck music", "sidechain", "background music"]
---

# 017 · Audio Ducking Auto Sidechain

**shared foundation** · audio · pipeline stage 90 · output: video

## Purpose & visual effect
Adds a music bed that automatically dips under your voice (sidechain) and swells back in the gaps.

## When to use
Any video with background music.

## When to skip
When music must stay at a fixed level (dance, montage without voice).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_017.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: video + music=track.mp3

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `music` | `` | music file (required) |
| `music_db` | `-16.0` | music level when nobody talks |
| `duck_db` | `10.0` | how far the music dips under speech |
| `attack_ms` | `60` | dip speed |
| `release_ms` | `400` | swell-back speed |
| `fade` | `1.5` | music fade in/out (s) |
| `loop` | `True` | loop the music if shorter than the video |

## Quick prompt usage
- By number: "Apply skill 017"
- With overrides: "Apply skill 017 with music="
- Example: "Apply skill 017 with music=bed.mp3 duck_db=12"
- In a recipe: "Edit this video using skills 004, 015, 017" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Travel & Automotive Vlog

