---
name: 042-aroll-picture-in-picture-circle
description: "Skill 042: Your webcam in a circular bubble with a ring and soft shadow in a corner, over a screen recording or B-roll. Use when the user says skill 042, 'aroll-picture-in-picture-circle', or asks to picture in picture, webcam bubble, face cam circle."
id: "042"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["picture in picture", "webcam bubble", "face cam circle"]
---

# 042 · Aroll Picture In Picture Circle

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 63 · output: video

## Purpose & visual effect
Your webcam in a circular bubble with a ring and soft shadow in a corner, over a screen recording or B-roll.

## When to use
Tutorials, screen walk-throughs, reacting to footage.

## When to skip
When the corner hides important UI (move it with corner=).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_042.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: main screen video + host=webcam.mp4

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `host` | `` | webcam/host clip shown in the bubble (required) |
| `size` | `0.28` | bubble height as a fraction of the frame |
| `corner` | `bottom-right` | bottom-right, bottom-left, top-right, top-left |
| `border` | `#FFFFFF` | ring colour |
| `audio` | `host` | host, main or mix |

## Quick prompt usage
- By number: "Apply skill 042"
- With overrides: "Apply skill 042 with host="
- Example: "Apply skill 042 with host=cam.mp4 corner=bottom-left"
- In a recipe: "Edit this video using skills 004, 015, 042" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

