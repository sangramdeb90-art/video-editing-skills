---
name: 166-image-smart-crop-resize
description: "Skill 166: Crops photos to any platform ratio (4:5 feed, 1:1, 9:16 story, 16:9 thumbnail) keeping faces in frame (eyes near the upper third), then resizes to the platform width. Use when the user says skill 166, 'image-smart-crop-resize', or asks to crop photo, resize for instagram, 4:5 crop, smart crop."
id: "166"
category: carousel
roll_type: image
dependencies: ["ffmpeg"]
trigger_keywords: ["crop photo", "resize for instagram", "4:5 crop", "smart crop"]
---

# 166 · Image Smart Crop Resize

**carousel & image (photos/slides)** · photo editing · pipeline stage 28 · output: image

## Purpose & visual effect
Crops photos to any platform ratio (4:5 feed, 1:1, 9:16 story, 16:9 thumbnail) keeping faces in frame (eyes near the upper third), then resizes to the platform width.

## When to use
Preparing photos for each platform; batch-cropping a shoot.

## When to skip
Group photos wider than the target ratio (use contain).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_166.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: photo or folder

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `aspect` | `4:5` | 4:5, 1:1, 9:16, 16:9, 3:4, 1.91:1 |
| `width` | `1080` | output width |
| `mode` | `cover` | cover (crop) or contain (blur pad) |

## Quick prompt usage
- By number: "Apply skill 166"
- With overrides: "Apply skill 166 with aspect=4:5"
- Example: "Apply skill 166 to photos/ with aspect=9:16"
- In a recipe: "Edit this video using skills 004, 015, 166" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Photo Post (enhance, grade, crop, export)

