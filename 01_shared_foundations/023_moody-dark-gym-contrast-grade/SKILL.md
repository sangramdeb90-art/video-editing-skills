---
name: 023-moody-dark-gym-contrast-grade
description: "Skill 023: Moody gym grade: deep blacks, crisp highlights, desaturated background while skin keeps its colour; optional vignette. Use when the user says skill 023, 'moody-dark-gym-contrast-grade', or asks to moody, dark gym look, gritty grade."
id: "023"
category: shared
roll_type: color
dependencies: ["ffmpeg"]
trigger_keywords: ["moody", "dark gym look", "gritty grade"]
---

# 023 · Moody Dark Gym Contrast Grade

**shared foundation** · colour · pipeline stage 52 · output: video

## Purpose & visual effect
Moody gym grade: deep blacks, crisp highlights, desaturated background while skin keeps its colour; optional vignette.

## When to use
Gym, training, motivational and night content.

## When to skip
Bright lifestyle/food content; underexposed footage (fix exposure first).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_023.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `amount` | `0.85` | 0-1 intensity |
| `vignette` | `0.25` | 0 = none, 0.5 = strong |

## Quick prompt usage
- By number: "Apply skill 023"
- With overrides: "Apply skill 023 with amount=0.85"
- Example: "Apply skill 023 with vignette=0.4"
- In a recipe: "Edit this video using skills 004, 015, 023" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

