---
name: 165-image-color-grade-lut
description: "Skill 165: Grades photos with the same looks as the videos (teal-orange, moody gym, crushed contrast, warm film, B&W) or your own .cube LUT, so carousels and reels match. Use when the user says skill 165, 'image-color-grade-lut', or asks to photo grade, photo lut, photo filter, preset."
id: "165"
category: carousel
roll_type: image
dependencies: ["ffmpeg"]
trigger_keywords: ["photo grade", "photo lut", "photo filter", "preset"]
---

# 165 · Image Color Grade Lut

**carousel & image (photos/slides)** · photo editing · pipeline stage 26 · output: image

## Purpose & visual effect
Grades photos with the same looks as the videos (teal-orange, moody gym, crushed contrast, warm film, B&W) or your own .cube LUT, so carousels and reels match.

## When to use
Matching a photo series to your reel grade; feed consistency.

## When to skip
Already-edited photos.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_165.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: photo or folder

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `look` | `teal_orange` | teal_orange, moody_gym, crush, warm_film, bw (or lut=) |
| `lut` | `` | your .cube file |
| `amount` | `1.0` | strength 0-1 |

## Quick prompt usage
- By number: "Apply skill 165"
- With overrides: "Apply skill 165 with look=teal_orange"
- Example: "Apply skill 165 to photos/ with look=moody_gym amount=0.8"
- In a recipe: "Edit this video using skills 004, 015, 165" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Photo Post (enhance, grade, crop, export)

