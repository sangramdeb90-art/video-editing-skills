---
name: 022-cinematic-teal-orange-lut
description: "Skill 022: Cinematic teal shadows + warm orange highlights with gentle S-curve contrast, while skin stays natural. Use when the user says skill 022, 'cinematic-teal-orange-lut', or asks to teal orange, cinematic grade, film look."
id: "022"
category: shared
roll_type: color
dependencies: ["ffmpeg"]
trigger_keywords: ["teal orange", "cinematic grade", "film look"]
---

# 022 · Cinematic Teal Orange Lut

**shared foundation** · colour · pipeline stage 52 · output: video

## Purpose & visual effect
Cinematic teal shadows + warm orange highlights with gentle S-curve contrast, while skin stays natural.

## When to use
Lifestyle, travel, car and cinematic B-roll; YouTube intros.

## When to skip
Brand colours that must stay exact; already heavily graded footage.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_022.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `amount` | `0.8` | 0-1 intensity |
| `protect_skin` | `True` | keep faces natural |

## Quick prompt usage
- By number: "Apply skill 022"
- With overrides: "Apply skill 022 with amount=0.8"
- Example: "Apply skill 022 with amount=0.6"
- In a recipe: "Edit this video using skills 004, 015, 022" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Car Review & Telemetry Reel, Long-Form Travel & Automotive Vlog

