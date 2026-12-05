---
name: 027-face-tracking-smart-reframe
description: "Skill 027: Reframes 16:9 to 9:16 / 1:1 / 4:5 with a smooth, gimbal-like crop that follows the speaker's face (dead zone so it never jitters, eyes kept on the upper third). Use when the user says skill 027, 'face-tracking-smart-reframe', or asks to reframe, vertical crop, make it 9:16, follow my face."
id: "027"
category: shared
roll_type: A-roll
dependencies: ["ffmpeg", "opencv-python"]
trigger_keywords: ["reframe", "vertical crop", "make it 9:16", "follow my face"]
---

# 027 · Face Tracking Smart Reframe

**shared foundation** · A-roll (the speaker) · pipeline stage 60 · output: video

## Purpose & visual effect
Reframes 16:9 to 9:16 / 1:1 / 4:5 with a smooth, gimbal-like crop that follows the speaker's face (dead zone so it never jitters, eyes kept on the upper third).

## When to use
Turning YouTube footage into reels/shorts; any crop where the speaker moves.

## When to skip
Two people far apart (use a split screen 110/111), screen recordings.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_027.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `aspect` | `9:16` | 9:16, 1:1, 4:5, 16:9 |
| `width` | `1080` | output width |
| `smooth` | `0.12` | follow speed (0.05 = lazy, 0.3 = snappy) |
| `x` | `-1.0` | fixed horizontal position 0-1 instead of tracking (-1 = track) |

## Quick prompt usage
- By number: "Apply skill 027"
- With overrides: "Apply skill 027 with aspect=9:16"
- Example: "Apply skill 027 with aspect=4:5"
- In a recipe: "Edit this video using skills 004, 015, 027" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Car Review & Telemetry Reel, Long Video -> Shorts

