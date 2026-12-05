---
name: 067-croll-donut-macro-pie-chart
description: "Skill 067: Animated macro donut: Protein / Carbs / Fats segments sweep in around a ring with grams and %, total kcal counting up in the middle. Use when the user says skill 067, 'croll-donut-macro-pie-chart', or asks to macros, donut chart, pie chart, calories breakdown."
id: "067"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["macros", "donut chart", "pie chart", "calories breakdown"]
---

# 067 · Croll Donut Macro Pie Chart

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Animated macro donut: Protein / Carbs / Fats segments sweep in around a ring with grams and %, total kcal counting up in the middle.

## When to use
Meal breakdowns, diet plans, food comparisons.

## When to skip
More than 4 segments.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_067.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `protein` | `40.0` | grams |
| `carbs` | `55.0` | grams |
| `fats` | `15.0` | grams |
| `title` | `Post-workout meal` | title |
| `start` | `1.0` | start |
| `dur` | `6.0` | length |
| `side` | `right` | left/right/center |

## Quick prompt usage
- By number: "Apply skill 067"
- With overrides: "Apply skill 067 with protein=40.0"
- Example: "Apply skill 067 with protein=35 carbs=60 fats=12"
- In a recipe: "Edit this video using skills 004, 015, 067" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

