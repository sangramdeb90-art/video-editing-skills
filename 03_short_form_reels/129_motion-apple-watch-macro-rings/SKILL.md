---
name: 129-motion-apple-watch-macro-rings
description: "Skill 129: Activity-ring style card: three concentric rings (e.g. Use when the user says skill 129, 'motion-apple-watch-macro-rings', or asks to activity rings, macro rings, apple watch rings, progress rings."
id: "129"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["activity rings", "macro rings", "apple watch rings", "progress rings"]
---

# 129 · Motion Apple Watch Macro Rings

**short-form reel (9:16)** · motion · pipeline stage 79 · output: video

## Purpose & visual effect
Activity-ring style card: three concentric rings (e.g. protein / carbs / fats or move / exercise / stand) fill to their percentages with labels and values.

## When to use
Macros, daily goals, step/calorie progress, habit tracking.

## When to skip
More than 3 metrics.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_129.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `rings` | `Protein::82::#FA114F|Carbs::64::#A6FF00|Fats::45::#00F0FF` | label::percent::colour joined with | |
| `title` | `TODAY` | title |
| `start` | `1.0` | start |
| `dur` | `4.0` | length |
| `y` | `0.3` | centre height |
| `x` | `0.5` | centre x |

## Quick prompt usage
- By number: "Apply skill 129"
- With overrides: "Apply skill 129 with rings=Protein::82::#FA114F|Carbs::64::#A6FF00|Fats::45::#00F0FF"
- Example: "Apply skill 129 with rings=Move::90::#FA114F|Exercise::60::#A6FF00|Stand::75::#00F0FF"
- In a recipe: "Edit this video using skills 004, 015, 129" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

