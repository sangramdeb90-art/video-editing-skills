---
name: 065-croll-animated-bar-chart-comparison
description: "Skill 065: Animated bar chart on a frosted card: bars spring up one by one, values count up, the winner glows in the accent colour. Use when the user says skill 065, 'croll-animated-bar-chart-comparison', or asks to bar chart, compare numbers, graph comparison."
id: "065"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["bar chart", "compare numbers", "graph comparison"]
---

# 065 · Croll Animated Bar Chart Comparison

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Animated bar chart on a frosted card: bars spring up one by one, values count up, the winner glows in the accent colour.

## When to use
Comparing macros, prices, HP, sales, test results.

## When to skip
More than ~6 bars (unreadable on phones).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_065.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `data` | `Chicken::31g|Paneer::18g|Eggs::13g|Dal::9g` | label::value pairs joined with | |
| `title` | `Protein per 100 g` | card title |
| `unit` | `` | unit appended to values |
| `start` | `1.0` | start (s/word) |
| `dur` | `6.0` | length (s) |
| `side` | `right` | left, right or center |
| `color` | `` | winner colour |

## Quick prompt usage
- By number: "Apply skill 065"
- With overrides: "Apply skill 065 with data=Chicken::31g|Paneer::18g|Eggs::13g|Dal::9g"
- Example: "Apply skill 065 with data=Tesla::450|BYD::420 title="Range (km)""
- In a recipe: "Edit this video using skills 004, 015, 065" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Science-Backed YouTube

