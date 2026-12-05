---
name: 043-aroll-picture-in-picture-rounded-rect
description: "Skill 043: Your camera in a 16:9 rounded-corner frame with a drop shadow in a corner, over the main video. Use when the user says skill 043, 'aroll-picture-in-picture-rounded-rect', or asks to pip, rounded pip, picture in picture box."
id: "043"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["pip", "rounded pip", "picture in picture box"]
---

# 043 · Aroll Picture In Picture Rounded Rect

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 63 · output: video

## Purpose & visual effect
Your camera in a 16:9 rounded-corner frame with a drop shadow in a corner, over the main video.

## When to use
Same as 042 when you want more of your body/hands visible.

## When to skip
Small phone screens where a 16:9 PiP gets tiny (use 110/111 split in reels).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_043.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: main video + host=camera.mp4

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `host` | `` | webcam/host clip shown in the bubble (required) |
| `size` | `0.28` | bubble height as a fraction of the frame |
| `corner` | `bottom-right` | bottom-right, bottom-left, top-right, top-left |
| `border` | `#FFFFFF` | ring colour |
| `audio` | `host` | host, main or mix |

## Quick prompt usage
- By number: "Apply skill 043"
- With overrides: "Apply skill 043 with host="
- Example: "Apply skill 043 with host=cam.mp4 size=0.3"
- In a recipe: "Edit this video using skills 004, 015, 043" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

