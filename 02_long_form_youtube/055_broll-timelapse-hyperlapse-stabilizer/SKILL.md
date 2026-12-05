---
name: 055-broll-timelapse-hyperlapse-stabilizer
description: "Skill 055: Turns long walking/driving clips into smooth hyperlapses: speeds up (x4-x20), heavily stabilises and removes exposure flicker. Use when the user says skill 055, 'broll-timelapse-hyperlapse-stabilizer', or asks to hyperlapse, timelapse, speed up smooth."
id: "055"
category: long-form
roll_type: B-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["hyperlapse", "timelapse", "speed up smooth"]
---

# 055 · Broll Timelapse Hyperlapse Stabilizer

**long-form YouTube (16:9)** · B-roll (cutaways) · pipeline stage 59 · output: video

## Purpose & visual effect
Turns long walking/driving clips into smooth hyperlapses: speeds up (x4-x20), heavily stabilises and removes exposure flicker.

## When to use
Drives, walks through cities, sunsets, gym setup sequences.

## When to skip
Clips with people talking (audio is dropped).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_055.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `speed` | `8.0` | speed-up factor |
| `smooth` | `40` | stabiliser smoothing |
| `deflicker` | `True` | remove brightness flicker |

## Quick prompt usage
- By number: "Apply skill 055"
- With overrides: "Apply skill 055 with speed=8.0"
- Example: "Apply skill 055 with speed=12"
- In a recipe: "Edit this video using skills 004, 015, 055" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Travel & Automotive Vlog

