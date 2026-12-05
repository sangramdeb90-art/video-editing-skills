---
name: 049-broll-before-after-wipe-slider
description: "Skill 049: Animated before/after comparison: a vertical wipe line with a handle sweeps across, revealing the AFTER clip/photo over the BEFORE, with labels. Use when the user says skill 049, 'broll-before-after-wipe-slider', or asks to before after, wipe comparison, slider reveal."
id: "049"
category: long-form
roll_type: B-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["before after", "wipe comparison", "slider reveal"]
---

# 049 · Broll Before After Wipe Slider

**long-form YouTube (16:9)** · B-roll (cutaways) · pipeline stage 67 · output: video

## Purpose & visual effect
Animated before/after comparison: a vertical wipe line with a handle sweeps across, revealing the AFTER clip/photo over the BEFORE, with labels.

## When to use
Transformations, colour grade reveals, renovations, car detailing, skin/hair results.

## When to skip
When the two shots are not aligned (use a split 035/123 instead).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_049.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `after` | `` | after clip/photo (required; this video is BEFORE) |
| `start` | `0.5` | start (s) |
| `dur` | `4.0` | length (s) |
| `labels` | `BEFORE|AFTER` | labels with | |
| `color` | `#FFFFFF` | line colour |

## Quick prompt usage
- By number: "Apply skill 049"
- With overrides: "Apply skill 049 with after="
- Example: "Apply skill 049 with after=after.jpg"
- In a recipe: "Edit this video using skills 004, 015, 049" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Transformation / Photo Comparison Reel

