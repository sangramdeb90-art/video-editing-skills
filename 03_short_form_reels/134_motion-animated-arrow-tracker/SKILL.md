---
name: 134-motion-animated-arrow-tracker
description: "Skill 134: A hand-drawn arrow that draws itself and keeps pointing at your face (tracked) or a fixed point, bobbing, with a label. Use when the user says skill 134, 'motion-animated-arrow-tracker', or asks to arrow, pointing arrow, arrow tracker."
id: "134"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["arrow", "pointing arrow", "arrow tracker"]
---

# 134 · Motion Animated Arrow Tracker

**short-form reel (9:16)** · motion · pipeline stage 77 · output: video

## Purpose & visual effect
A hand-drawn arrow that draws itself and keeps pointing at your face (tracked) or a fixed point, bobbing, with a label.

## When to use
"This guy", pointing at a product, highlighting something in frame.

## When to skip
When the target moves out of frame.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_134.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `target` | `face` | face or x,y (0-1) |
| `label` | `ME` | label at the arrow tail |
| `start` | `` | start (s/word) |
| `dur` | `3.0` | length |
| `from_side` | `right` | arrow comes from left or right |
| `color` | `` | colour |

## Quick prompt usage
- By number: "Apply skill 134"
- With overrides: "Apply skill 134 with target=face"
- Example: "Apply skill 134 with label="THIS" target=0.3,0.6"
- In a recipe: "Edit this video using skills 004, 015, 134" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

