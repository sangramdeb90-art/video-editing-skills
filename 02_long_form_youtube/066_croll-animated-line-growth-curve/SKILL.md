---
name: 066-croll-animated-line-growth-curve
description: "Skill 066: A glowing line graph draws itself across a frosted card with a filled area and a counting end value: progress over time. Use when the user says skill 066, 'croll-animated-line-growth-curve', or asks to line graph, growth curve, progress chart."
id: "066"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["line graph", "growth curve", "progress chart"]
---

# 066 · Croll Animated Line Growth Curve

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
A glowing line graph draws itself across a frosted card with a filled area and a counting end value: progress over time.

## When to use
Fat loss, strength progress, subscribers, EV charging curve, price history.

## When to skip
Noisy data with many points (simplify to 4-10 points).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_066.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `data` | `W1::82|W4::80|W8::77|W12::74 kg` | label::value points joined with | |
| `title` | `Bodyweight` | card title |
| `start` | `1.0` | start |
| `dur` | `6.0` | length |
| `side` | `right` | left, right or center |
| `color` | `` | line colour |

## Quick prompt usage
- By number: "Apply skill 066"
- With overrides: "Apply skill 066 with data=W1::82|W4::80|W8::77|W12::74 kg"
- Example: "Apply skill 066 with data=Jan::10|Jun::40|Dec::120 title=Subscribers (K)"
- In a recipe: "Edit this video using skills 004, 015, 066" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

