---
name: 118-reel-face-lock-center-stabilizer
description: "Skill 118: Locks your face to the centre of the frame (tracks it every 0.1 s and crops around it with a small zoom), so walk-and-talk and handheld selfie shots feel steady. Use when the user says skill 118, 'reel-face-lock-center-stabilizer', or asks to face lock, center my face, stabilize face, face tracking stabilizer."
id: "118"
category: reel
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["face lock", "center my face", "stabilize face", "face tracking stabilizer"]
---

# 118 · Reel Face Lock Center Stabilizer

**short-form reel (9:16)** · A-roll (the speaker) · pipeline stage 60 · output: video

## Purpose & visual effect
Locks your face to the centre of the frame (tracks it every 0.1 s and crops around it with a small zoom), so walk-and-talk and handheld selfie shots feel steady.

## When to use
Handheld/walking selfie reels, gimbal-free vlogs.

## When to skip
Tripod shots (no need), wide shots with several people.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_118.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `zoom` | `1.15` | crop zoom (room to move) |
| `y` | `0.4` | where the face sits vertically (0-1) |
| `smooth` | `0.35` | smoothing 0-1 |

## Quick prompt usage
- By number: "Apply skill 118"
- With overrides: "Apply skill 118 with zoom=1.15"
- Example: "Apply skill 118 with zoom=1.2"
- In a recipe: "Edit this video using skills 004, 015, 118" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

