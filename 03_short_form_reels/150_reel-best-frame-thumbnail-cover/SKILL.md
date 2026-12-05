---
name: 150-reel-best-frame-thumbnail-cover
description: "Skill 150: Picks the best cover frame (sharp, face big and centred, eyes-height in the upper third, bright) and makes a 1080x1920 cover with a bold title inside the grid-safe centre (also exports the 4:5 profile-grid crop). Use when the user says skill 150, 'reel-best-frame-thumbnail-cover', or asks to thumbnail, cover, reel cover, best frame."
id: "150"
category: reel
roll_type: export
dependencies: ["ffmpeg"]
trigger_keywords: ["thumbnail", "cover", "reel cover", "best frame"]
---

# 150 · Reel Best Frame Thumbnail Cover

**short-form reel (9:16)** · export · pipeline stage 100 · output: file

## Purpose & visual effect
Picks the best cover frame (sharp, face big and centred, eyes-height in the upper third, bright) and makes a 1080x1920 cover with a bold title inside the grid-safe centre (also exports the 4:5 profile-grid crop).

## When to use
Every reel, at the end.

## When to skip
When you already designed a cover.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_150.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `title` | `` | cover title (default: none) |
| `at` | `` | force a time instead of auto |
| `samples` | `40` | frames to score |
| `color` | `` | title accent colour |
| `font` | `` | title font (default theme / Anton) |

## Quick prompt usage
- By number: "Apply skill 150"
- With overrides: "Apply skill 150 with title="
- Example: "Apply skill 150 with title="PROTEIN MYTH""
- In a recipe: "Edit this video using skills 004, 015, 150" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Hinglish Fitness Myth-Busting Reel, High-Retention Instagram Reel

