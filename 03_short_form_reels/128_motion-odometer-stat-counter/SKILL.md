---
name: 128-motion-odometer-stat-counter
description: "Skill 128: A big number rolls up like an odometer (each digit scrolls vertically, eases into place) with a label: 0 -> 1,00,000. Use when the user says skill 128, 'motion-odometer-stat-counter', or asks to counter, odometer, number count up, stat counter."
id: "128"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["counter", "odometer", "number count up", "stat counter"]
---

# 128 · Motion Odometer Stat Counter

**short-form reel (9:16)** · motion · pipeline stage 79 · output: video

## Purpose & visual effect
A big number rolls up like an odometer (each digit scrolls vertically, eases into place) with a label: 0 -> 1,00,000.

## When to use
Stats, prices, follower counts, calories, reps, kg lifted.

## When to skip
More than 2 numbers at once (use 138).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_128.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `value` | `1,00,000` | final number (commas/₹/% kept) |
| `label` | `FOLLOWERS IN 30 DAYS` | label under it |
| `start` | `1.0` | start (s/word) |
| `dur` | `3.0` | length |
| `roll` | `1.4` | roll time |
| `y` | `0.3` | centre height |
| `color` | `` | number colour |

## Quick prompt usage
- By number: "Apply skill 128"
- With overrides: "Apply skill 128 with value=1,00,000"
- Example: "Apply skill 128 with value=₹45,000 label="SAVED IN 6 MONTHS""
- In a recipe: "Edit this video using skills 004, 015, 128" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Car Review & Telemetry Reel

