---
name: 008-dead-frame-blur-filter
description: "Skill 008: Removes accidental pocket/floor shots, lens-cap black, and badly out-of-focus stretches by scoring sharpness and brightness every 0.25 s. Use when the user says skill 008, 'dead-frame-blur-filter', or asks to remove blurry, pocket shots, out of focus, dead frames."
id: "008"
category: shared
roll_type: A-roll
dependencies: ["ffmpeg", "opencv-python"]
trigger_keywords: ["remove blurry", "pocket shots", "out of focus", "dead frames"]
---

# 008 · Dead Frame Blur Filter

**shared foundation** · A-roll (the speaker) · pipeline stage 12 · output: video

## Purpose & visual effect
Removes accidental pocket/floor shots, lens-cap black, and badly out-of-focus stretches by scoring sharpness and brightness every 0.25 s.

## When to use
Raw vlog/B-roll dumps from phones and action cams, gimbal footage with fumbles at the start/end.

## When to skip
Intentionally dark or soft-focus shots (night, dreamy B-roll): raise the thresholds or skip.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_008.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `blur` | `0.18` | cut where sharpness < this x the clip median |
| `dark` | `18.0` | cut where mean brightness (0-255) is below this |
| `min_len` | `0.5` | only cut bad stretches longer than this (s) |
| `dry_run` | `False` | only list bad ranges |

## Quick prompt usage
- By number: "Apply skill 008"
- With overrides: "Apply skill 008 with blur=0.18"
- Example: "Apply skill 008 with blur=0.25"
- In a recipe: "Edit this video using skills 004, 008, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Travel & Automotive Vlog

