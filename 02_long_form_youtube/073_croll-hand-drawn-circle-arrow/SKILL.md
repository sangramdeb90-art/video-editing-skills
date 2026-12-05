---
name: 073-croll-hand-drawn-circle-arrow
description: "Skill 073: Marker doodle that draws itself: a rough circle around a detail and/or an arrow pointing at it, in red or yellow, with an optional label. Use when the user says skill 073, 'croll-hand-drawn-circle-arrow', or asks to circle it, draw arrow, point at, hand drawn circle."
id: "073"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["circle it", "draw arrow", "point at", "hand drawn circle"]
---

# 073 · Croll Hand Drawn Circle Arrow

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 81 · output: video

## Purpose & visual effect
Marker doodle that draws itself: a rough circle around a detail and/or an arrow pointing at it, in red or yellow, with an optional label.

## When to use
Pointing at a detail in a screenshot, product, form fault, number on screen.

## When to skip
Pointing at faces (never cover the face).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_073.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `target` | `0.5,0.5,0.2,0.15` | area to circle: x,y,w,h as fractions (x,y = centre) |
| `mode` | `both` | circle, arrow or both |
| `color` | `#FF3B30` | marker colour |
| `label` | `` | small label near the arrow tail |
| `start` | `1.0` | start (s/word) |
| `dur` | `3.5` | length |

## Quick prompt usage
- By number: "Apply skill 073"
- With overrides: "Apply skill 073 with target=0.5,0.5,0.2,0.15"
- Example: "Apply skill 073 with target=0.7,0.3,0.15,0.1 color=#FFE600 label=HERE"
- In a recipe: "Edit this video using skills 004, 015, 073" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

