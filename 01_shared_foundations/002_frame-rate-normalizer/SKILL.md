---
name: 002-frame-rate-normalizer
description: "Skill 002: Converts variable-frame-rate phone footage to a constant 24/25/30/60 fps so audio stays in sync and cuts land on frames. Use when the user says skill 002, 'frame-rate-normalizer', or asks to vfr, variable frame rate, audio drifting, convert to 30fps."
id: "002"
category: shared
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["vfr", "variable frame rate", "audio drifting", "convert to 30fps", "normalize frame rate"]
---

# 002 · Frame Rate Normalizer

**shared foundation** · A-roll (the speaker) · pipeline stage 10 · output: video

## Purpose & visual effect
Converts variable-frame-rate phone footage to a constant 24/25/30/60 fps so audio stays in sync and cuts land on frames.

## When to use
Phone/screen recordings (probe shows VFR), mixing cameras with different rates, before any frame-accurate editing.

## When to skip
Camera footage that is already constant frame rate at the project rate.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_002.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `fps` | `30` | target frame rate: 24, 25, 30, 50 or 60 |
| `method` | `dup` | dup (drop/duplicate frames, clean), blend (frame blending), mci (motion-interpolated, slow) |

## Quick prompt usage
- By number: "Apply skill 002"
- With overrides: "Apply skill 002 with fps=30"
- Example: "Apply skill 002 with fps=60"
- In a recipe: "Edit this video using skills 002, 004, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Travel & Automotive Vlog

