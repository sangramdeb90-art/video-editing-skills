---
name: 112-reel-green-screen-subject-cutout
description: "Skill 112: Cuts you out of the background (AI person segmentation, no green screen needed; or a real chroma key) and places you over a new background: image, video, colour, gradient or a dark blur. Use when the user says skill 112, 'reel-green-screen-subject-cutout', or asks to green screen, remove background, cutout, background replace."
id: "112"
category: reel
roll_type: layout
dependencies: ["ffmpeg"]
trigger_keywords: ["green screen", "remove background", "cutout", "background replace"]
---

# 112 · Reel Green Screen Subject Cutout

**short-form reel (9:16)** · layout · pipeline stage 57 · output: video

## Purpose & visual effect
Cuts you out of the background (AI person segmentation, no green screen needed; or a real chroma key) and places you over a new background: image, video, colour, gradient or a dark blur.

## When to use
Talking over a screenshot/article/video, studio look from a messy room, news-style reels.

## When to skip
Fast motion/hair-heavy shots with the AI mode (edges shimmer); use mode=chroma with a real green screen.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_112.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `bg` | `blur` | background: image/video path, #colour, gradient or blur |
| `mode` | `ai` | ai or chroma |
| `key` | `#00FF00` | chroma colour (mode=chroma) |
| `start` | `0.0` | start |
| `end` | `` | end (default whole video) |
| `edge` | `0.6` | edge softness 0-1 |

## Quick prompt usage
- By number: "Apply skill 112"
- With overrides: "Apply skill 112 with bg=blur"
- Example: "Apply skill 112 with bg=screenshot.png"
- In a recipe: "Edit this video using skills 004, 015, 112" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

