---
name: 143-reel-optical-flow-motion-blur
description: "Skill 143: Adds natural motion blur to fast movement (whip pans, sped-up clips, fast cuts): fast mode blends neighbouring frames; flow mode smears each pixel along its own motion (OpenCV optical flow) for a cinematic 180° shutter look. Use when the user says skill 143, 'reel-optical-flow-motion-blur', or asks to motion blur, optical flow blur, shutter blur."
id: "143"
category: reel
roll_type: grade
dependencies: ["ffmpeg"]
trigger_keywords: ["motion blur", "optical flow blur", "shutter blur"]
---

# 143 · Reel Optical Flow Motion Blur

**short-form reel (9:16)** · grade · pipeline stage 59 · output: video

## Purpose & visual effect
Adds natural motion blur to fast movement (whip pans, sped-up clips, fast cuts): fast mode blends neighbouring frames; flow mode smears each pixel along its own motion (OpenCV optical flow) for a cinematic 180° shutter look.

## When to use
Sped-up B-roll (116), phone footage shot at high shutter speed, transitions.

## When to skip
Talking heads (softens the face).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_143.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `mode` | `fast` | fast or flow |
| `strength` | `0.6` | 0-1 blur amount |
| `start` | `0.0` | start |
| `end` | `` | end |

## Quick prompt usage
- By number: "Apply skill 143"
- With overrides: "Apply skill 143 with mode=fast"
- Example: "Apply skill 143 with mode=flow start=3 end=6"
- In a recipe: "Edit this video using skills 004, 015, 143" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

