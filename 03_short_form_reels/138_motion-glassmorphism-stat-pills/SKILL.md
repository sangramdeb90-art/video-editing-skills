---
name: 138-motion-glassmorphism-stat-pills
description: "Skill 138: Stacked frosted-glass pills ('Protein 32 g', 'Calories 410'...) that slide in one after another with counting numbers. Use when the user says skill 138, 'motion-glassmorphism-stat-pills', or asks to stat pills, glass pills, macros overlay, stats list."
id: "138"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["stat pills", "glass pills", "macros overlay", "stats list"]
---

# 138 · Motion Glassmorphism Stat Pills

**short-form reel (9:16)** · motion · pipeline stage 79 · output: video

## Purpose & visual effect
Stacked frosted-glass pills ("Protein 32 g", "Calories 410"...) that slide in one after another with counting numbers.

## When to use
Recipe macros, spec lists, results, price breakdowns.

## When to skip
More than 5 items.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_138.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `items` | `Protein::32 g|Calories::410|Carbs::38 g|Fats::9 g` | label::value joined with | |
| `start` | `1.0` | start (s/word) |
| `dur` | `5.0` | length |
| `side` | `left` | left or right |
| `y` | `0.24` | top of the stack (0-1) |
| `stagger` | `0.25` | delay between pills |

## Quick prompt usage
- By number: "Apply skill 138"
- With overrides: "Apply skill 138 with items=Protein::32 g|Calories::410|Carbs::38 g|Fats::9 g"
- Example: "Apply skill 138 with items="Price::₹899|Rating::4.8|Delivery::1 day""
- In a recipe: "Edit this video using skills 004, 015, 138" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

