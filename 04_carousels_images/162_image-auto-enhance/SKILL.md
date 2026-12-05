---
name: 162-image-auto-enhance
description: "Skill 162: One-click photo fix: neutral white balance, auto levels (clips 0.3% ends), gentle local contrast ('clarity'), a little vibrance and sharpening. Use when the user says skill 162, 'image-auto-enhance', or asks to enhance photo, fix photo, auto enhance, improve image."
id: "162"
category: carousel
roll_type: image
dependencies: ["ffmpeg"]
trigger_keywords: ["enhance photo", "fix photo", "auto enhance", "improve image"]
---

# 162 · Image Auto Enhance

**carousel & image (photos/slides)** · photo editing · pipeline stage 20 · output: image

## Purpose & visual effect
One-click photo fix: neutral white balance, auto levels (clips 0.3% ends), gentle local contrast ("clarity"), a little vibrance and sharpening. Works on one photo or a whole folder.

## When to use
Every phone photo before posting; gym/progress photos in bad light.

## When to skip
Photos you already graded.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_162.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: photo or folder

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `wb` | `0.6` | white balance correction 0-1 |
| `clarity` | `0.5` | local contrast 0-1 |
| `vibrance` | `0.12` | colour boost |
| `sharpen` | `0.6` | sharpening 0-1.5 |

## Quick prompt usage
- By number: "Apply skill 162"
- With overrides: "Apply skill 162 with wb=0.6"
- Example: "Apply skill 162 to photos/ with clarity=0.7"
- In a recipe: "Edit this video using skills 004, 015, 162" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Photo Post (enhance, grade, crop, export), YouTube Thumbnail from a Frame

