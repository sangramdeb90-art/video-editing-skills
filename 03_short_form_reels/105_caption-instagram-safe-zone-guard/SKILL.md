---
name: 105-caption-instagram-safe-zone-guard
description: "Skill 105: Finds the best caption height for this reel: inside Instagram/TikTok safe zones (top bar, bottom caption/handle, right-side buttons) and away from the face. Use when the user says skill 105, 'caption-instagram-safe-zone-guard', or asks to safe zone, instagram safe area, caption position, ui overlap."
id: "105"
category: reel
roll_type: captions
dependencies: ["ffmpeg"]
trigger_keywords: ["safe zone", "instagram safe area", "caption position", "ui overlap"]
---

# 105 · Caption Instagram Safe Zone Guard

**short-form reel (9:16)** · captions · pipeline stage 2 · output: file

## Purpose & visual effect
Finds the best caption height for this reel: inside Instagram/TikTok safe zones (top bar, bottom caption/handle, right-side buttons) and away from the face. Saves it to theme.json so every caption/graphic skill uses it, and writes a guide PNG.

## When to use
Every reel, before the caption skills (it runs first automatically in a recipe).

## When to skip
16:9 videos.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_105.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `band` | `auto` | auto, upper, middle or lower |
| `at` | `` | frame time for the guide image (default middle) |

## Quick prompt usage
- By number: "Apply skill 105"
- With overrides: "Apply skill 105 with band=auto"
- Example: "Apply skill 105"
- In a recipe: "Edit this video using skills 004, 015, 105" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Hinglish Fitness Myth-Busting Reel, High-Retention Instagram Reel, My Hinglish Fitness Reel (clean, voice untouched), Format 1 · Mono Gold Depth (B&W + 3D text behind you), Long Video -> Shorts

