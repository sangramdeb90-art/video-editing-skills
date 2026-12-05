---
name: 053-broll-camera-viewfinder-rec-overlay
description: "Skill 053: Camera viewfinder look: blinking REC dot, running timecode, focal length, ISO, shutter, battery, corner brackets and a centre cross. Use when the user says skill 053, 'broll-camera-viewfinder-rec-overlay', or asks to viewfinder, rec overlay, camera hud, camcorder."
id: "053"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["viewfinder", "rec overlay", "camera hud", "camcorder"]
---

# 053 · Broll Camera Viewfinder Rec Overlay

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 82 · output: video

## Purpose & visual effect
Camera viewfinder look: blinking REC dot, running timecode, focal length, ISO, shutter, battery, corner brackets and a centre cross.

## When to use
Behind-the-scenes, vlog intros, "filming this" moments, nostalgic camcorder feel.

## When to skip
Clean professional tutorials.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_053.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `start` | `0.0` | start (s/word) |
| `dur` | `6.0` | length (s) |
| `focal` | `24mm` | focal length label |
| `iso` | `ISO 800` | ISO label |
| `shutter` | `1/50` | shutter label |
| `color` | `#FFFFFF` | HUD colour |

## Quick prompt usage
- By number: "Apply skill 053"
- With overrides: "Apply skill 053 with start=0.0"
- Example: "Apply skill 053 with focal=35mm"
- In a recipe: "Edit this video using skills 004, 015, 053" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

