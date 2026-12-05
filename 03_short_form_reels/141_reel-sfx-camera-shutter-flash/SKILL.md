---
name: 141-reel-sfx-camera-shutter-flash
description: "Skill 141: Photo moment: a camera shutter click with a quick white flash (2-3 frames), like a picture being taken. Use when the user says skill 141, 'reel-sfx-camera-shutter-flash', or asks to camera shutter, photo flash, snapshot."
id: "141"
category: reel
roll_type: sound
dependencies: ["ffmpeg"]
trigger_keywords: ["camera shutter", "photo flash", "snapshot"]
---

# 141 · Reel Sfx Camera Shutter Flash

**short-form reel (9:16)** · sound · pipeline stage 76 · output: video

## Purpose & visual effect
Photo moment: a camera shutter click with a quick white flash (2-3 frames), like a picture being taken.

## When to use
Before/after shots, "caught in 4K", freeze frames, product shots.

## When to skip
Overuse.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_141.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `` | times/words joined with | (required) |
| `flash` | `0.85` | flash strength 0-1 |
| `level_db` | `-16.0` | shutter level |

## Quick prompt usage
- By number: "Apply skill 141"
- With overrides: "Apply skill 141 with at="
- Example: "Apply skill 141 with at=word:photo"
- In a recipe: "Edit this video using skills 004, 015, 141" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

