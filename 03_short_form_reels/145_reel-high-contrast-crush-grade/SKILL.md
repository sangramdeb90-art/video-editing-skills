---
name: 145-reel-high-contrast-crush-grade
description: "Skill 145: Punchy high-contrast grade: crushed blacks, bright skin-safe mids, slightly desaturated colours, a touch of sharpening: the gritty 'viral edit' look. Use when the user says skill 145, 'reel-high-contrast-crush-grade', or asks to contrast grade, crushed blacks, gritty grade, viral look."
id: "145"
category: reel
roll_type: grade
dependencies: ["ffmpeg"]
trigger_keywords: ["contrast grade", "crushed blacks", "gritty grade", "viral look"]
---

# 145 · Reel High Contrast Crush Grade

**short-form reel (9:16)** · grade · pipeline stage 52 · output: video

## Purpose & visual effect
Punchy high-contrast grade: crushed blacks, bright skin-safe mids, slightly desaturated colours, a touch of sharpening: the gritty "viral edit" look.

## When to use
Gym, motivation, street, car reels.

## When to skip
Soft aesthetic/wedding/food content.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_145.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `amount` | `1.0` | grade strength 0-1 |
| `sharpen` | `0.6` | sharpening 0-1.5 |

## Quick prompt usage
- By number: "Apply skill 145"
- With overrides: "Apply skill 145 with amount=1.0"
- Example: "Apply skill 145 with amount=0.8"
- In a recipe: "Edit this video using skills 004, 015, 145" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

